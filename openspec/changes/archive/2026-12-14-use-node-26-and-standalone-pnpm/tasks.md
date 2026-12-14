# Tasks

## 1. Local tooling

- [x] 1.1 Update the Node version, app engines, Makefile and quick start. Verify both frozen installs on Node 26 with standalone pnpm.

## 2. GitHub Actions

- [x] 2.1 Install pnpm from the relevant manifest in each job. Check the workflow syntax and confirm all commands run without Corepack.

## 3. Integration

- [x] 3.1 Run make check, make build, make mobile-check, make mobile-build and the web deployment dry run. Record results and check that lockfiles stay unchanged.

## Verification

Tested with Node 26.15.0 and pnpm 10.34.9 in an isolated checkout. Both frozen installs passed. The workflow parsed as YAML, all shell steps passed bash syntax checks and both app directories resolved the pinned pnpm.

All checks and builds above passed, including six backend tests with disposable MongoDB available and two web tests. Expo exported Android and iOS bundles. API generation and route generation left no diff, and both lockfiles were unchanged. Wrangler validated the web assets in dry-run mode only.
