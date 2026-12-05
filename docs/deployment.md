# Deployment

Use separate Clerk instances and MongoDB databases for development and production. Keep secrets in the host's environment settings. Values embedded by Vite or Expo are public.

## 1. MongoDB Atlas

Create an Atlas database user scoped to the application database and copy a TLS-enabled `mongodb+srv://` URI into Railway's `MONGODB_URI`. Set `MONGODB_DATABASE` explicitly. Configure Atlas network access for the Railway service's egress, using a static egress or private connectivity when available. Review snapshot availability, retention, and restore procedures for the selected Atlas tier. [Atlas network access](https://www.mongodb.com/docs/atlas/security/ip-access-list/) · [Atlas backups](https://www.mongodb.com/docs/atlas/backup/cloud-backup/overview/)

## 2. FastAPI on Railway

Create a Railway backend service for CLI deployments. GitHub Actions uploads `services/backend/` as the source root, so leave the service's **Root Directory** and config-file override blank. Railway reads `railway.toml` and the Dockerfile at the uploaded root. Its pre-deploy hook runs `python -m migrations` and must succeed before Railway starts the new release and checks `/api/v1/ready`. Uvicorn binds to `0.0.0.0` on the assigned `PORT`. The image runs as a non-root user.

Set these Railway variables before deploying.

| Variable | Value |
| --- | --- |
| `APP_ENV` | `production` |
| `MONGODB_URI`, `MONGODB_DATABASE` | Atlas TLS URI and database name |
| `CORS_ORIGINS`, `CLERK_AUTHORIZED_PARTIES` | JSON arrays of exact production web origins, e.g. `["https://app.example.com"]` |
| `CLERK_SECRET_KEY`, `CLERK_ISSUER` | Production Clerk secret and the exact HTTPS JWT issuer |
| `CLERK_WEBHOOK_SIGNING_SECRET` | Optional secret from the production webhook endpoint |
| `AI_MODEL` and corresponding key | Optional provider and model configuration |

Generate a Railway domain or use a custom API domain. Check readiness through HTTPS. Use `MONGODB_MAX_POOL_SIZE` to budget connections per process when adding replicas. [Railway config as code](https://docs.railway.com/reference/config-as-code) · [Railway monorepos](https://docs.railway.com/guides/monorepo)

## 3. Web app on Cloudflare Workers

Set the Worker name in `apps/web-app/wrangler.toml` for your project. GitHub Actions builds the web app from `apps/web-app/` and Wrangler uploads `dist/` with SPA fallback. Attach your web domain and add it to Railway CORS, Clerk authorized parties, and the production Clerk domain settings. [Static asset SPA routing](https://developers.cloudflare.com/workers/static-assets/routing/single-page-application/)

## 4. Enable CI-gated releases

In GitHub **Settings → Secrets and variables → Actions**, configure the production values below. Use a Railway project token scoped to your production environment and a Cloudflare token with Workers Scripts Edit access scoped to your account. Atlas and backend credentials stay in Railway. [Railway CLI deployment](https://docs.railway.com/cli/deploying) · [Cloudflare GitHub Actions](https://developers.cloudflare.com/workers/ci-cd/external-cicd/github-actions/)

| Type | Name | Value |
| --- | --- | --- |
| Variable | `RAILWAY_PROJECT_ID`, `RAILWAY_ENVIRONMENT_ID`, `RAILWAY_SERVICE_ID` | IDs of the production Railway destination |
| Variable | `CLOUDFLARE_ACCOUNT_ID` | Cloudflare account ID |
| Variable | `VITE_API_URL`, `VITE_CLERK_PUBLISHABLE_KEY` | Public HTTPS API origin and matching Clerk publishable key |
| Secret | `RAILWAY_TOKEN` | Production Railway project token |
| Secret | `CLOUDFLARE_API_TOKEN` | Cloudflare Workers deployment token |

Disable direct GitHub autodeploys in Railway and Cloudflare if those integrations are connected. Set the repository variable `STARTER_DEPLOY_PRODUCTION` to `true` after configuring both hosts. The next push to `main` runs the release after the web, API, and Expo CI jobs pass. Pull requests run CI, including the migration rehearsal, with a disposable MongoDB database.

GitHub Actions validates the production web build before uploading the backend. Railway applies the production migrations and health-checks the new release. GitHub Actions publishes the web assets only after Railway confirms that deployment succeeded and the configured API URL responds to readiness. If the Railway release fails, inspect its pre-deploy and deployment logs for the commit shown in the Actions run.

Register new migrations in `services/backend/migrations/__main__.py`. Make each migration safe to retry after a partial failure and compatible with the currently live release. For a local rehearsal, run `make build-api && make check-migrations`. The rehearsal runs Railway's configured hook twice from the production image and checks the baseline user uniqueness index. After the first release, verify the landing page readiness indicator and try email and Google sign-in with your production Clerk instance.

## Mobile projects

Use a reachable HTTPS API URL and assign the app its own iOS bundle identifier and Android package name when it is ready for distribution. Configure Expo development builds and native Clerk sign-in as part of the mobile project's specification when you add authenticated screens. [Expo app configuration](https://docs.expo.dev/versions/latest/config/app/) · [Clerk for Expo](https://clerk.com/docs/expo/getting-started/quickstart)
