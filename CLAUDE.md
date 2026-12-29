# CLAUDE.md

GitHub profile README. `README.md` and `activity/` are generated: never edit them by hand.

## Files

- `scripts/build_readme.py`: writes `README.md` and `activity/graph-{light,dark}-<hash>.svg` from `profile.json`, the
  GitHub repos API and the public contribution calendar. Stdlib only. Stops before writing if any source fails.
- `scripts/build_banner.py`: draws `banner/{desk,phone}.svg` from the GitHub display name. Needs `pyfiglet`.
- `.github/workflows/refresh.yml`: runs both scripts weekly (Mon 00:17 UTC), on dispatch, and on pushes touching
  `profile.json` or `scripts/**`. Commits only if output changed.

## Repo rules (all read from GitHub)

- Shown: public, not fork, not archived, has a description. No description = hidden.
- Line: the description. Leading emoji: the project's emoji (none → `ungrouped.emoji`).
- Group: topic = heading lowercased, non-alphanumerics → `-` (`ai-agents`, `apps`, `developer-tools`). No topic → More.
- Title: repo name. Order: last pushed first. Stars shown from `STARS_FROM` (1).

## Layout

Banner → role → streaks → 31-day graph → projects → ForkLift card.

Removed on purpose, don't re-add: greeting, intro, Activity heading, squares, yearly count, Elsewhere links, coffee
button, titles in profile.json.

## Commands

```sh
git checkout -- README.md activity && git clean -fd activity && git pull --rebase   # always before editing: bot commits too
GITHUB_TOKEN=$(gh auth token) python -I scripts/build_readme.py
gh workflow run refresh.yml -R ankitpandey2708/ankitpandey2708
```

## Constraints

- No alerts, issues or steps Ankit has to remember.
- "Sort my new profile repos": suggest a topic and emoji for each repo under More; apply with `gh repo edit` only after
  Ankit agrees.
- `bruce` repo: its code is proprietary, never edit or copy it. Description and topics are fine.
- udayanwalvekar/udayanwalvekar has no license: ideas only, no code.
