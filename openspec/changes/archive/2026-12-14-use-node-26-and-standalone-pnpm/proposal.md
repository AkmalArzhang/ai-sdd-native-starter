# Proposal

## Why

Node 26 LTS ships without Corepack. The starter needs a way to run its pinned pnpm on a fresh machine and in GitHub Actions.

## What Changes

- **BREAKING** Raise the minimum Node version to 26 and require standalone pnpm for local development.
- Run pnpm directly and provision it in all three workflow jobs. Keep the existing pnpm version and frozen installs.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The tooling changes preserve existing setup, verification and release behavior.

## Impact

Both app manifests, the Node version file, Makefile, quick start and GitHub Actions workflow change. API and database behavior stay the same.
