## Cursor Cloud specific instructions

- Run the API in development mode with `uvicorn app:app --reload --host 0.0.0.0 --port 8000`.
- Use `ruff check .` for linting and `pytest` for tests.
- The `/analyze` endpoint works without `OPENAI_API_KEY` by returning a local fallback summary; set `OPENAI_API_KEY` to enable OpenAI-backed analysis.
