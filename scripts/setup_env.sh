#!/usr/bin/env bash
set -e
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python scripts/build_knowledge_base.py
