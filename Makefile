.PHONY: check contracts db dashboard mobile

check:
	python -m pip check
	python -m ruff check .
	python -m ruff format --check .
	python -m pytest -q

contracts:
	python -m packages.events

db:
	python -m packages.configuration.setup
	docker compose up -d --wait
	python -m scripts.diagnostics.database
	python -m backend.database.connect

dashboard:
	cd apps/dashboard && npm ci && npm test && npm run build && npm run check

mobile:
	pwsh -NoProfile -File scripts/development/android.ps1
