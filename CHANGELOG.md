# Changelog

Release steps:
1. Run `python -m pytest` here and in each `twwh3_*` mod (they all use this code at once).
2. Bump `version` in `pyproject.toml`; move the Unreleased notes under `## [X.Y.Z] - YYYY-MM-DD`.
3. Commit as `<summary> (X.Y.Z)` and tag: `git tag -a vX.Y.Z -m "vX.Y.Z"`.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- MIT license.

## [0.1.0] - 2026-12-14

### Added
- One command line for all my Warhammer III mods, replacing the copies in each mod: `deploy` builds a mod's
  pack and copies it to the game, `list` and `extract` look inside any pack.
- Modules the mods' own scripts use: packs, db tables, launcher thumbnails, and Lua mocks for tests.
- A skill for starting or changing a Warhammer III mod (`skill/twwh3-modding`, linked into `~/.claude/skills`).
