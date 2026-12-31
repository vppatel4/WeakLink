# Settings come from .env (copy .env.example to .env first).
-include .env
export

# The virtual environment keeps python in a different folder on Windows.
ifeq ($(OS),Windows_NT)
  SYSTEM_PYTHON ?= py -3.11
  PYTHON := .venv/Scripts/python.exe
else
  SYSTEM_PYTHON ?= python3.11
  PYTHON := .venv/bin/python
endif

.PHONY: help install up down psql load quality model kpis analyze export excel site test

help:
	@echo make install - create the virtual environment and install packages
	@echo make up      - start Postgres
	@echo make down    - stop Postgres and keep its data
	@echo make psql    - open a SQL prompt in the database
	@echo make load    - load the CSV files and write the data profile
	@echo make quality - run the data quality checks
	@echo make model   - build the staging tables and star schema
	@echo make kpis    - create the KPI views
	@echo make analyze - run the analysis
	@echo make export  - write the CSV files for Power BI
	@echo make excel   - create the Excel workbook, without the Pivot sheet
	@echo make site    - export the results and build the website
	@echo make test    - run the tests

install:
	$(SYSTEM_PYTHON) -m venv .venv
	$(PYTHON) -m pip install -r requirements.txt

up:
	docker compose up -d --wait

down:
	docker compose down

psql:
	docker compose exec db psql -U $(POSTGRES_USER) -d $(POSTGRES_DB)

load:
	$(PYTHON) python/load_raw.py
	$(PYTHON) python/profile_data.py

quality:
	$(PYTHON) python/run_quality_checks.py

model:
	$(PYTHON) python/run_sql.py sql/01_staging.sql sql/03_star_schema.sql sql/04_kpi_views.sql

kpis:
	$(PYTHON) python/run_sql.py sql/04_kpi_views.sql

analyze:
	$(PYTHON) python/run_analysis_queries.py
	$(PYTHON) python/stats_tests.py
	$(PYTHON) python/impact_estimate.py
	$(PYTHON) -m nbconvert --to notebook --execute --inplace notebooks/eda.ipynb

export:
	$(PYTHON) python/export_mart.py

excel:
	$(PYTHON) python/make_excel.py

site:
	$(PYTHON) python/export_site_data.py
	cd site && npm ci && npm run build

test:
	$(PYTHON) -m pytest -q
