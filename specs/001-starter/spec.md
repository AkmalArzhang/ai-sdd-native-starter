# Starter specification

## Developer onboarding

A developer can copy the GitHub template, install locked dependencies, and start web, API, and MongoDB without cloud credentials. The landing page reports service health. The optional Expo app can report health independently.

## Authenticated workflow

With a configured Clerk instance, a user can sign in with email or Google, see their application profile, and create, read, edit and delete private notes. Notes belonging to another user are inaccessible. Clerk user events can update the local profile safely when deliveries repeat or arrive out of order.

## AI workflow

A signed-in user can request a structured summary of their own note with a configured model. The provider receives that note, model execution has a bounded runtime and usage, and successful usage is persisted. Automated tests run with a mock model.

## Verification

CI checks lint, formatting, types, tests, production builds and generated API drift. Deployment docs explain how to configure Railway, Cloudflare, Atlas, Clerk and model credentials.
