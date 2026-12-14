# Design

## Context

Web and Expo have independent manifests and lockfiles. CI runs in three fresh environments and deployment commands run inside the web directory.

## Goals / Non-Goals

Use the same package manager in development and CI. Preserve app dependencies, lockfiles and production release gates.

## Decisions

- Select Node 26 through .node-version and raise the minimum in both manifests. Keep the existing lower-bound convention so future versions can be tested.
- Use the npm bundled with Node to install the pnpm version from the relevant manifest in each job. This avoids a separate setup action or another copy of the version number. Developers install pnpm once per Node installation.

## Risks / Trade-offs

- A fresh runner needs npm registry access to install pnpm. Perform setup before dependency installation and keep frozen installs.
- A Node upgrade can expose bundler incompatibilities. Exercise both native exports and the web build with a deployment dry run.

## Migration Plan

Install Node 26 and pnpm before running Make. Reverting the tooling changes restores the previous setup without a data migration.
