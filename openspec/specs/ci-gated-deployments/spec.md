# CI-gated deployments

## Purpose

Release the backend and web app through GitHub Actions after verification and database migrations.

## Requirements

### Requirement: Production release prerequisites

The workflow SHALL deploy production only for an opted-in push to `main` after all CI jobs succeed.

#### Scenario: Rehearsing migrations in CI

- **WHEN** the Web and API CI job builds the production image
- **THEN** it runs Railway's configured migration hook twice against disposable MongoDB and verifies the user uniqueness index

#### Scenario: Pull request checks

- **WHEN** a pull request triggers the workflow
- **THEN** CI runs without production credentials

### Requirement: Deploy the backend before the web app

Railway SHALL apply production migrations and confirm that the uploaded backend is healthy before GitHub Actions publishes the web app to Cloudflare.

#### Scenario: A release step fails

- **WHEN** a required CI check, production migration, or backend release fails
- **THEN** the workflow blocks the next release step

#### Scenario: A new commit arrives during a release

- **WHEN** a push to `main` arrives while a release is running
- **THEN** the running release can finish its migration without being canceled by the newer run
