.DEFAULT_GOAL := help
.PHONY: help install check build test lint format serve clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies with uv
	uv sync --all-groups

check: ## Check every entry and source; fails if a fact lacks a source or a client name appears
	@test -f content/denylist.txt || echo "Warning: no content/denylist.txt, so client names are not checked. See content/denylist.example.txt"
	uv run lnp-portal check

build: ## Check, then write dist/lnp-portal.html (one self-contained file)
	uv run lnp-portal build

test: ## Run the tests
	uv run pytest -q

lint: ## Lint and type-check
	uv run ruff format --check . && uv run ruff check . && uv run ty check src/

format: ## Format code
	uv run ruff format .

serve: build ## Build, then serve dist/ on http://localhost:8765
	cd dist && python3 -m http.server 8765

clean: ## Remove build output and caches
	rm -rf dist .pytest_cache .ruff_cache .coverage
