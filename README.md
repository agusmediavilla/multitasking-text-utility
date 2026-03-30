# Multitasking Text Utility

A minimal AI Engineering project that receives a user question, queries the OpenAI API, returns a valid JSON response, and logs execution metrics such as tokens, latency, and estimated cost.

## Project goal

This project simulates a lightweight assistant for customer support agents.  
For any incoming question, the system returns a structured JSON object with:

- `answer`
- `confidence`
- `actions`
- `category`

The project also logs usage metrics for monitoring cost and performance.

## Repository structure

```text
src/
  __init__.py
  run_query.py
  core.py
  metrics.py
  schema.py
  safety.py
prompts/
  main_prompt.md
metrics/
  metrics.csv
reports/
  PI_report_en.md
tests/
  test_core.py
conftest.py
.env.example
.gitignore
README.md
requirements.txt