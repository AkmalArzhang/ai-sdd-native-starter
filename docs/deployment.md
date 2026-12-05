# Deployment

Use separate Clerk instances and MongoDB databases for development and production. Keep secrets in the host's environment settings. Values embedded by Vite or Expo are public.

## 1. MongoDB Atlas

Create an Atlas database user scoped to the application database and copy a TLS-enabled `mongodb+srv://` URI into Railway's `MONGODB_URI`. Set `MONGODB_DATABASE` explicitly. Configure Atlas network access for the Railway service's egress, using a static egress or private connectivity when available. Review snapshot availability, retention, and restore procedures for the selected Atlas tier. [Atlas network access](https://www.mongodb.com/docs/atlas/security/ip-access-list/) · [Atlas backups](https://www.mongodb.com/docs/atlas/backup/cloud-backup/overview/)

## 2. FastAPI on Railway

Connect the GitHub repo and set the service **Root Directory** to `/services/backend`. Set **Config File** to `/services/backend/railway.toml` because the config-file path is repository-relative. The config uses the Dockerfile, runs baseline migration before starting the container, and checks `/api/v1/ready`. Uvicorn binds to `0.0.0.0` on the assigned `PORT`. The image runs as a non-root user.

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

Connect the GitHub repo to a Workers Builds project. Set the root directory to `apps/web-app` and the deployed Worker name to the name in `wrangler.toml`. Rename the Worker for each fork. The config serves `dist/` using SPA fallback, including direct navigation to `/notes` and the Clerk routes.

- Set `NODE_VERSION=24` and `SKIP_DEPENDENCY_INSTALL=1` in the Workers Builds environment when using the explicit install below.
- Set the build-time `VITE_API_URL` to the HTTPS Railway API origin and `VITE_CLERK_PUBLISHABLE_KEY` to the matching production Clerk publishable key.
- Set the build command to `corepack pnpm install --frozen-lockfile && corepack pnpm build`.
- Set the deploy command to `corepack pnpm exec wrangler deploy`.
- Build when `apps/web-app/**` or `packages/api-contract/**` changes. Attach your app domain and add it to Railway CORS, Clerk authorized parties, and the production Clerk domain settings.

After the first deploy, verify the landing page readiness indicator, navigate directly to a protected route, and test email and Google sign-in with the production Clerk instance. [Workers Builds](https://developers.cloudflare.com/workers/ci-cd/builds/) · [Static asset SPA routing](https://developers.cloudflare.com/workers/static-assets/routing/single-page-application/)

## Mobile projects

Use a reachable HTTPS API URL and assign the app its own iOS bundle identifier and Android package name when it is ready for distribution. Configure Expo development builds and native Clerk sign-in as part of the mobile project's specification when you add authenticated screens. [Expo app configuration](https://docs.expo.dev/versions/latest/config/app/) · [Clerk for Expo](https://clerk.com/docs/expo/getting-started/quickstart)
