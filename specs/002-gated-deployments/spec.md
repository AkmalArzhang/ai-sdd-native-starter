# CI-gated deployments

A project owner can opt in to automatic production deployments for pushes to `main`. The release requires every CI job to pass for that push, including a migration rehearsal against disposable MongoDB.

Railway must finish the production migration and report the new backend healthy before GitHub Actions publishes the web app. A failed check, migration, or backend release blocks the next release step. Pull requests run the checks without production credentials.
