# CLAUDE.md

This repo is Ankit's GitHub profile README (github.com/ankitpandey2708). `README.md` is **generated**: never edit it by
hand. Change `profile.json` or `scripts/`, then rebuild.

## How it works

- `scripts/build_readme.py` writes `README.md` and the contribution graph (`activity/graph-{light,dark}-<hash>.svg`)
  from `profile.json`, the GitHub API (public repos: description, topics, homepage, stars) and the public contribution
  calendar (`github.com/users/<login>/contributions`). Stdlib only. Every source is read before anything is written;
  if one fails, the script exits with `::error::` and changes nothing.
- `scripts/build_banner.py` draws `banner/desk.svg` and `banner/phone.svg` ("ANKIT PANDEY" in FIGlet ANSI Shadow,
  orange `#D77757`). Run it only when the name changes; it needs `pip install pyfiglet`. The banner is committed.
- `.github/workflows/refresh.yml` runs the build weekly (Mondays 00:17 UTC), on manual dispatch, and on pushes to `main`
  that touch `profile.json` or `scripts/**`. It commits `README.md` and `activity/` as `github-actions[bot]` only when
  they changed.

Picture file names carry a content hash because GitHub caches images for minutes: a changed image gets a new URL.
The script deletes old `activity/*.svg` files itself.

## Which repos show, and where

All of this is read from GitHub, not from `profile.json`:

- A public, non-fork, non-archived repo shows **only if it has a GitHub description**; the description is its line.
  No description = hidden. This profile repo itself is always skipped.
- Its group is a GitHub topic made from a heading in `profile.json` `groups`: lowercase, runs of non-alphanumerics to
  `-` ("AI & agents" → `ai-agents`, "Apps" → `apps`, "Developer tools" → `developer-tools`). Renaming a heading
  changes its topic, so the repos in that group must be retagged.
- A repo with no group topic goes under `ungrouped.heading` ("More"), shown last, with no tag needed.
- Within a group, repos are ordered most recently pushed first. Star counts show from 1 star (`STARS_FROM` in the script).
- A repo shows under its GitHub name (no title overrides, by Ankit's choice). Its emoji is the emoji at the start of
  its description ("💰 Hinglish-first…"), stripped from the line; none → `ungrouped.emoji`. A homepage URL becomes a
  `live` link (`npm` for npmjs.com).

## Page layout (top to bottom)

Banner → role line → streak line (current / longest, from the last year's calendar) → 31-day contribution line graph
(orange, light/dark via `<picture>`) → Projects by group → ForkLift card ("Open source").

Removed on purpose; don't add them back unasked: greeting heading, intro line, "Activity" heading, contribution squares,
yearly count (GitHub's own calendar shows both), Elsewhere/social links (GitHub's sidebar shows them), Buy Me A Coffee.

## Commands

```sh
GITHUB_TOKEN=$(gh auth token) python -I scripts/build_readme.py   # rebuild locally (token avoids API rate limits)
python -I scripts/build_banner.py                                 # only if the name changes
gh workflow run refresh.yml -R ankitpandey2708/ankitpandey2708     # refresh on GitHub now
```

## Before pushing

The bot commits too, so the local README and `activity/` go stale. Reset them and pull first, or the pull conflicts:

```sh
git checkout -- README.md activity && git clean -fd activity && git pull --rebase
```

Then rebuild, commit, push. A push touching `profile.json` or `scripts/` triggers a workflow run; check it with
`gh run list -R ankitpandey2708/ankitpandey2708 -L 1`.

## Ankit's preferences

- **Zero maintenance.** No alerts, issues, reminders or required steps. Remembering topic names should never be needed.
  When asked to "sort my new profile repos": find repos sitting under More, suggest a group (and an emoji to put at the
  start of the description), add them with `gh repo edit <repo> --add-topic <topic>` / `--description` after Ankit agrees, then run the workflow.
- Don't touch the `bruce` repo (proprietary; it has no description, so it stays hidden).
- Visual style follows udayanwalvekar/udayanwalvekar (banner, grouped projects with emoji). That repo has no license:
  take ideas, not code.
