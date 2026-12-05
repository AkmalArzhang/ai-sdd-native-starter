SHELL := /bin/bash
PNPM ?= corepack pnpm
BACKEND := services/backend
WEB := apps/web-app
MOBILE := apps/mobile-app

.PHONY: setup dev db migrate check-migrations test lint format typecheck generate-api check build build-web build-api mobile-setup mobile-dev mobile-check mobile-build

setup:
	@test -f $(BACKEND)/.env || cp $(BACKEND)/.env.example $(BACKEND)/.env
	@test -f $(WEB)/.env || cp $(WEB)/.env.example $(WEB)/.env
	cd $(BACKEND) && uv sync --locked
	cd $(WEB) && $(PNPM) install --frozen-lockfile

dev: db
	bash scripts/dev.sh $(PNPM)

db:
	docker compose up -d --wait mongo

migrate:
	cd $(BACKEND) && uv run --frozen python -m migrations

check-migrations: db
	cd $(BACKEND) && uv run --frozen python -m scripts.check_migrations

test:
	@if [ -z "$${TEST_MONGODB_URI:-}" ]; then $(MAKE) db; fi
	cd $(BACKEND) && TEST_MONGODB_URI="$${TEST_MONGODB_URI:-mongodb://127.0.0.1:27017}" uv run --frozen pytest
	cd $(WEB) && $(PNPM) test

lint:
	cd $(BACKEND) && uv run --frozen ruff check && uv run --frozen ruff format --check
	cd $(WEB) && $(PNPM) lint

format:
	cd $(BACKEND) && uv run --frozen ruff check --fix && uv run --frozen ruff format
	cd $(WEB) && $(PNPM) format

typecheck:
	cd $(BACKEND) && uv run --frozen pyright
	cd $(WEB) && $(PNPM) typecheck

generate-api:
	@set -e; contract_dir=$$(mktemp -d); trap 'rm -rf "$$contract_dir"' EXIT; \
	(cd $(BACKEND) && uv run --frozen python -m scripts.export_openapi) > "$$contract_dir/openapi.json"; \
	cd $(WEB) && $(PNPM) exec openapi-typescript "$$contract_dir/openapi.json" -o ../../packages/api-contract/schema.d.ts

check: lint typecheck test

build: build-web build-api

build-web:
	cd $(WEB) && $(PNPM) build

build-api:
	docker build -t ai-native-starter-api:local $(BACKEND)

mobile-setup:
	@test -f $(MOBILE)/.env || cp $(MOBILE)/.env.example $(MOBILE)/.env
	cd $(MOBILE) && $(PNPM) install --frozen-lockfile

mobile-dev:
	cd $(MOBILE) && $(PNPM) start

mobile-check:
	cd $(MOBILE) && $(PNPM) typecheck

mobile-build:
	cd $(MOBILE) && $(PNPM) export:native
