// Runs `astro build`, and with --reuse keeps the dist/ that is there when it was built from the
// same files. Copy this file unchanged between sites.
//
// The usual round is `pnpm build`, the prose review, then `pnpm verify`, which would build the
// same site a second time. After a build this script records in node_modules/.cache/build.json a
// hash of all the build can read (every file of the site but those in SKIP, the installed
// packages, Node's version, SITE_URL) and one of dist/ (each file's name, size and time of
// writing). With --reuse it builds only when one of the two differs. The deploy (CI set) always
// builds, and so does BUILD_REUSE=0.

import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('../', import.meta.url));
const STAMP = join(ROOT, 'node_modules', '.cache', 'build.json');
// Not read by the build: output, caches, the prose ledger (written between build and verify), tests.
const SKIP = new Set(['.git', '.github', '.astro', 'node_modules', 'dist', 'reviews', 'tests', 'cache', '__pycache__']);

const NONE = new Set();

function* walk(dir, skip) {
	for (const e of readdirSync(join(ROOT, dir), { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1))) {
		if (skip.has(e.name)) continue;
		const rel = join(dir, e.name);
		const folder = e.isDirectory() || (e.isSymbolicLink() && statSync(join(ROOT, rel), { throwIfNoEntry: false })?.isDirectory());
		if (folder) yield* walk(rel, skip);
		else yield rel;
	}
}

function inputs() {
	const h = createHash('sha1').update(`${process.version}\0${process.env.SITE_URL ?? ''}\0`);
	for (const file of [...walk('', SKIP), 'node_modules/.pnpm/lock.yaml']) {
		const path = join(ROOT, file);
		h.update(`${file}\0`).update(existsSync(path) ? readFileSync(path) : '-').update('\0');
	}
	return h.digest('hex');
}

function output() {
	if (!existsSync(join(ROOT, 'dist'))) return null;
	const h = createHash('sha1');
	for (const file of walk('dist', NONE)) {
		const s = statSync(join(ROOT, file));
		h.update(`${file}\0${s.size}\0${s.mtimeMs}\0`);
	}
	return h.digest('hex');
}

const args = process.argv.slice(2);
const reuse = args.includes('--reuse') && !process.env.CI && process.env.BUILD_REUSE !== '0';
const before = inputs();
if (reuse && existsSync(STAMP)) {
	const last = JSON.parse(readFileSync(STAMP, 'utf8'));
	if (last.inputs === before && last.output === output()) {
		console.log(`build: dist/ of ${last.built} is from the same files, kept (BUILD_REUSE=0 builds again)`);
		process.exit(0);
	}
}
rmSync(STAMP, { force: true });
const astro = join(ROOT, 'node_modules', 'astro', 'bin', 'astro.mjs');
const run = spawnSync(process.execPath, [astro, 'build', ...args.filter((a) => a !== '--reuse')], { cwd: ROOT, stdio: 'inherit' });
if (run.status !== 0) process.exit(run.status ?? 1);
// Recorded only when nothing changed while it was building.
if (inputs() === before) {
	mkdirSync(dirname(STAMP), { recursive: true });
	writeFileSync(STAMP, JSON.stringify({ inputs: before, output: output(), built: new Date().toISOString() }));
}
