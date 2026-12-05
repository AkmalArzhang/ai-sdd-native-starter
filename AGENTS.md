# Working in this repository

- Read [.specify/memory/constitution.md](.specify/memory/constitution.md) and the relevant directory under [specs/](specs/) before making significant changes.
- Use the bundled Spec Kit skills in `.agents/skills/`. Start with `$speckit-specify`, then `$speckit-plan`, `$speckit-tasks` and `$speckit-implement`. Keep acceptance criteria and verification results alongside the spec.
- Start at `services/backend/app/main.py` for the API, `apps/web-app/src/routes/` for web navigation and `apps/mobile-app/App.tsx` for Expo. The optional mobile app has its own dependency lockfile.
- Keep authorization on the API. Scope queries by the authenticated MongoDB user ID. Validate data at HTTP, webhook and model boundaries. Keep credentials out of logs, client bundles and git.
- Use FastAPI's OpenAPI contract for types. Run `make generate-api` after API contract changes and regenerate TanStack routes through Vite. Commit the generated files.
- Run `make check` and `make build` before opening a PR. Run `make mobile-check` when mobile code changes. Add behavior tests when the change would otherwise leave a regression uncovered.
