# AI Native Starter

A reusable monorepo with a FastAPI backend, React web app, and optional Expo and React Native app. The web example covers Clerk sign-in, private note CRUD, an application profile, and structured Pydantic AI summaries. The mobile starter checks the same backend readiness endpoint.

## Repository layout

```text
apps/
  web-app/               React, Vite, TanStack Router and Query, Tailwind, shadcn/ui
  mobile-app/            Expo and React Native for iOS and Android
services/
  backend/               FastAPI, Beanie, async PyMongo, Clerk, Pydantic AI
packages/
  api-contract/          Generated TypeScript contract shared by both apps
openspec/
  specs/                 Current behavior by capability
  changes/               Proposed changes and completed change archives
```

Add deployable interfaces under `apps/` and backend services under `services/` as they are needed. Keep dependencies and lockfiles owned by each app or service. Add a package under `packages/` when multiple consumers need to share code or a contract.

## Quick start

Install Python 3.12, [uv](https://docs.astral.sh/uv/getting-started/installation/), Node 26 LTS, Docker Compose v2, Bash, and Make.

Install pnpm once for your Node installation. Run this from the repository root to use the version pinned in the web app. Both apps currently use the same version.

```sh
npm install --global "$(node -p "require('./apps/web-app/package.json').packageManager")"
```

Start the web app and API from the repository root.

```sh
make setup
make dev
```

- Web at [localhost:3000](http://localhost:3000)
- API liveness at [localhost:8000/api/v1/health](http://localhost:8000/api/v1/health) and MongoDB readiness at [localhost:8000/api/v1/ready](http://localhost:8000/api/v1/ready)
- API reference at [localhost:8000/docs](http://localhost:8000/docs), ReDoc at [localhost:8000/redoc](http://localhost:8000/redoc), and the schema at [localhost:8000/openapi.json](http://localhost:8000/openapi.json)

The first run works with local MongoDB and blank provider settings. The landing page reports readiness. Set up Clerk to unlock the protected routes, then configure a model to enable note summaries. `make setup` copies the env templates once and leaves your values intact.

| Env file | What to configure |
| --- | --- |
| [services/backend/.env.example](services/backend/.env.example) | MongoDB URI and database, allowed origins, Clerk secret and issuer, optional webhook signing secret, and optional AI provider key |
| [apps/web-app/.env.example](apps/web-app/.env.example) | Clerk publishable key. Vite proxies API requests locally. Set `VITE_API_URL` to the deployed API origin for production builds. |
| [apps/mobile-app/.env.example](apps/mobile-app/.env.example) | `EXPO_PUBLIC_API_URL`, reachable from your simulator or phone |

Use the same hostname throughout Clerk development. In the Clerk dashboard enable email and Google, then copy the publishable key to the web env and the secret key and instance Frontend API URL to the backend env. Add the web origin to the configured CORS and Clerk authorized-party lists. The optional `CLERK_JWT_KEY` accepts the instance's public PEM for networkless verification. For profile updates after signup, subscribe a Clerk webhook to `user.created` and `user.updated` at `/api/v1/webhooks/clerk` using a reachable HTTPS URL and copy its signing secret. Users are provisioned on first authenticated request even when the webhook is disabled. [Clerk authentication](https://clerk.com/docs/guides/overview) · [Clerk webhook sync](https://clerk.com/docs/guides/development/webhooks/syncing)

Set `AI_MODEL` to `openai:<model>`, `anthropic:<model>`, or `google:<model>` and add the corresponding backend API key. Select a model that supports tool calls and structured output. A summary request sends the selected note text to that provider. MongoDB retains run metadata such as token usage and duration. [Pydantic AI models](https://ai.pydantic.dev/models/overview/)

### Optional mobile app

```sh
make mobile-setup
make mobile-dev
```

Set the API URL in `apps/mobile-app/.env` before starting Expo. Use `http://127.0.0.1:8000` for an iOS simulator and `http://10.0.2.2:8000` for a standard Android emulator. For a phone on the same network, start the backend with `DEV_API_HOST=0.0.0.0 make dev` and use your computer's LAN IP, or use a reachable HTTPS deployment. Android emulators can also use the LAN binding. Open with a compatible Expo Go client or your own development build. The scaffold covers the public readiness screen. Native sign-in, notes, and store packaging are extension points. [Expo development builds](https://docs.expo.dev/develop/development-builds/introduction/)

### Commands

| Command | What it does |
| --- | --- |
| `make setup`, `make dev` | Install the locked web and backend dependencies, then start both with hot reload and local MongoDB |
| `make test` | Run pytest against disposable databases in local MongoDB and run Vitest |
| `make lint`, `make format`, `make typecheck` | Run Ruff, Biome, Pyright, and TypeScript |
| `make generate-api` | Regenerate the shared contract from FastAPI OpenAPI |
| `make check` | Run lint, type checks, and tests |
| `make build` | Build the production web assets and backend Docker image |
| `make migrate` | Apply versioned migrations against the configured MongoDB database |
| `make check-migrations` | Rehearse the Railway migration hook in the locally built API image |
| `make mobile-check`, `make mobile-build` | Type-check Expo and export iOS and Android JavaScript bundles |

## Extending the starter

Read [AGENTS.md](AGENTS.md) and the relevant [OpenSpec spec](openspec/specs/) before significant changes. Install the CLI to use the bundled Codex skills.

```sh
npm install -g @fission-ai/openspec@2.3.0
```

1. Run `$openspec-propose` in Codex with the change you want, then review the proposal and requirements.
2. Run `$openspec-apply-change` to implement the tasks and verify the result.
3. Run `$openspec-archive-change` to update the specs and archive the completed change.

Run `openspec validate --all --strict` to check the Markdown specs and active changes.

- Keep HTTP entry points in `services/backend/app/routers/`. Keep Beanie documents in `models/`, public schemas in `schemas/`, and multi-step behavior in `services/`. The private-notes routes demonstrate per-user scoping and cursor pagination.
- For API changes, edit the Python request and response models, then run `make generate-api`. For web routes, edit `apps/web-app/src/routes/`, then run `make typecheck`. Commit both generated files. CI checks for drift.
- Add a versioned migration for persistent schema changes and run it before deploying code that depends on it. The baseline creates the initial collections and indexes. Development initializes indexes on startup.

See the [deployment guide](docs/deployment.md) to enable CI-gated releases to Railway and Cloudflare with MongoDB Atlas. Use **Use this template** on GitHub to start a fresh project history, or fork when you want to retain the starter's history and relationship.
