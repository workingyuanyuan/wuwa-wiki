# Agent test, 2026-12-09, before publishing

14 questions (`questions.json`). One Claude Sonnet 5.5 reader per run, a fetch tool of 5,000 characters per call, at most 3 fetches per question, local serving at `http://127.0.0.1:4412/wuwa-wiki/`. Questions, expected answers and scores by the author of the site. Fetches are counted from the logs in this folder.

## Original sources

Start URLs: the official news page and the Fandom wiki. The news page returned 22 characters of whitespace (its content needs scripts); Fandom answered HTTP 403. 0 of 14 answered.

## This site, first run (`fetch-site.log`)

| Question | Score | Fetches | Note |
| --- | --- | --- | --- |
| q01 | pass | 2 | |
| q02 | pass | 1 | |
| q03 | pass | 1 | |
| q04 | pass | 1 | |
| q05 | partial | 2 | the uncertain timing of the Awakening left out |
| q06 | pass | 2 | |
| q07 | right, over the limit | 4 | the reader fetched the same page twice |
| q08 | partial | 3 | the five 3-piece-only sets were far down a 43,000-character page |
| q09 | pass | 1 | |
| q10 | pass | 1 | |
| q11 | fail | 4 | `story/` named the chapters but not their acts; the reader tried Chapters III, II and IV |
| q12 | fail | 3 | the choice is about 30,000 characters into an 83,680-character act page |
| q13 | pass | 3 | |
| q14 | pass | 1 | |

## Changes, then reruns of the misses

- `sonatas`: the caveat names the six sets without 2-piece and 5-piece effects.
- `story/`: the chapter table lists each chapter's act titles.
- `story/chapter-N/`: the act table gives each act's number of quests.

| Question | Score | Fetches | Note |
| --- | --- | --- | --- |
| q08 | pass | 2 | from the caveat (`fetch-site-rerun.log`) |
| q11 | partial | 3 | chapter, act, quests and version right; the Rover qualifier, which is on the act page, not read (`fetch-site-rerun2.log`) |
| q12 | fail | 3 | unchanged: a line deep in a transcript page is out of reach in 3 fetches (`fetch-site-rerun.log`) |

## Result

After the changes: 10 pass, 2 partial (q05, q11), 1 right but over the limit (q07), 1 fail (q12). Original sources: 0 of 14.
