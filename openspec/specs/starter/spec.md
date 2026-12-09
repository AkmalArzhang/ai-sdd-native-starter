# AI Native Starter

## Purpose

Provide a reusable FastAPI, React, and Expo starter with local development, authentication, and AI summaries.

## Requirements

### Requirement: Local development

The starter SHALL support local web, API, and MongoDB development without cloud credentials.

#### Scenario: First run

- **WHEN** a developer copies the starter and runs `make setup` and `make dev`
- **THEN** the project installs locked dependencies and starts the web app, API, and local MongoDB
- **AND** the web landing page reports API and database readiness

#### Scenario: Optional Expo app

- **WHEN** a developer starts the Expo app with a reachable API URL
- **THEN** the app reports readiness from the same backend

### Requirement: Authenticated notes

The web app SHALL support Clerk email and Google sign-in, application profiles, and private notes.

#### Scenario: Signed-in user manages notes

- **WHEN** a user signs in through a configured Clerk instance
- **THEN** the user can view their application profile and create, read, edit, and delete their notes
- **AND** other users cannot access those notes

#### Scenario: Repeated Clerk profile event

- **WHEN** Clerk delivers duplicate or out-of-order profile events
- **THEN** the application keeps one user profile and retains the latest profile data

### Requirement: AI summaries

The backend SHALL support structured summaries of a signed-in user's notes with a configured model.

#### Scenario: Summarizing a note

- **WHEN** a signed-in user requests a summary for their own note
- **THEN** the selected model receives the note and returns a structured summary within configured execution and usage limits
- **AND** the backend persists successful run metadata

### Requirement: Repository checks

CI SHALL verify formatting, lint, types, tests, generated API contracts, and production builds.

#### Scenario: Running CI

- **WHEN** a pull request or push to `main` triggers CI
- **THEN** the workflow checks the web, API, and mobile projects
- **AND** automated AI tests run with a mock model
