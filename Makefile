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

.PHONY: help install up down psql

help:
	@echo make install - create the virtual environment and install packages
	@echo make up      - start Postgres
	@echo make down    - stop Postgres and keep its data
	@echo make psql    - open a SQL prompt in the database

install:
	$(SYSTEM_PYTHON) -m venv .venv
	$(PYTHON) -m pip install -r requirements.txt

up:
	docker compose up -d --wait

down:
	docker compose down

psql:
	docker compose exec db psql -U $(POSTGRES_USER) -d $(POSTGRES_DB)
