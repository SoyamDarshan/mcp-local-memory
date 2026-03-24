# Security and Privacy Checklist

This project may run with local paths, editor config, and personal machine details.
Use this checklist before every commit and release.

## Never commit local machine metadata

- Do not commit `.cursor/`, `.serena/`, editor state, terminal transcripts, or local cache folders.
- Do not commit absolute machine paths in docs or config examples.
- Use placeholders in docs, e.g. `/absolute/path/to/...` instead of user-specific paths.

## Never commit secrets

- Do not commit `.env` files, access tokens, API keys, cookies, or credentials.
- Use environment variables at runtime and keep sample values generic.

## Review before commit

- Run:
  - `git status`
  - `git diff --staged`
- Verify staged changes do not include:
  - personal usernames/home paths
  - secret tokens
  - workspace-local editor config

## If sensitive data was committed

1. Remove tracking for local files (example: `git rm --cached <file>`).
2. Add ignore rules so it cannot be recommitted.
3. Rewrite history to purge sensitive content from all commits.
4. Force-push rewritten history.
5. Rotate any exposed secrets immediately.

## Recommended defaults for this repo

- Keep `.cursor/` and `.serena/` ignored.
- Keep `chroma_db/` ignored (local data store).
- Prefer Docker/env-based runtime configuration over hardcoded paths.
