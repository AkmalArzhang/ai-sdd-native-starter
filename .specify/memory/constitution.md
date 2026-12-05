# AI Native Starter Constitution

## Simplicity

Use descriptive names, direct control flow, focused functions and composition. Prefer explicit code and ordinary functions. Introduce dependencies and abstractions only when they remove demonstrated complexity. Reuse existing framework capabilities.

## Code quality

Use strong typing, validate at system boundaries, and keep formatting automated. Let comments explain decisions. Surface errors with enough context to diagnose them. Keep HTTP schemas separate from persistence models.

## Architecture

Start with a modular monolith. Isolate external integrations, keep business logic independently testable, and favor compatible API changes. Keep the API stateless so it can be scaled horizontally. Make schema changes through versioned migrations. Derive client API types from OpenAPI.

## Testing

Test externally visible behavior. Mock external services and AI models, use real MongoDB for persistence tests, and add browser coverage where it protects a critical journey. Pass relevant formatting, lint, type, test and build checks before landing a change.

## AI coding agents

Read AGENTS.md and the applicable spec first. Preserve established conventions and generated-file boundaries. Keep changes scoped, record significant architectural decisions, verify through execution, and disclose assumptions and limitations. Never grant models unrestricted or destructive tools. Enforce authorization in application code before invoking a model or its tools.

## Governance

The constitution guides specs, plans and reviews. Update it alongside a rationale when a governing decision changes.

**Version**: 1.0.0 | **Ratified**: 2026-12-04 | **Last amended**: 2026-12-04
