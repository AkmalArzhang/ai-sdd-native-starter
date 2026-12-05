# CI-gated deployments plan

Use one migration entry point in Make and Railway. In CI, run Railway's configured hook twice in the built API image against a fresh database. Verify the user uniqueness index.

Gate a push-only production job on both existing CI jobs. Prepare the production web build, wait for the Railway CLI to confirm success for the uploaded release, then publish the static assets through Wrangler. Serialize main runs so a newer push leaves any running migration time to finish.
