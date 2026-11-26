> **The class "Search, Paging, Sorting and Semantic Search" changed this project (25 Nov 2026).** New: `app/routers/search.py` (`POST` and `GET /api/v1/products/search`, `GET /api/v1/products/search/meaning`; this router is included BEFORE the products router, or `GET /products/search` goes to "get one product" and gives 422), `app/schemas/search.py`, `app/services/search_service.py`, `ProductRepository.search_text` (optional boxes, page, size up to 50, sort by title, price or stock, the id last), the meaning search (`app/services/embedding_client.py`, `app/services/meaning_search.py`, `app/schemas/meaning.py`, `scripts/embed_products.py`, the migration `product embedding` with a `TEXT` column, the setting `GEMINI_API_KEY`), `tools/walk.py`, `seed/scale-200k.sql`, and the folder `given/` (`level1`: the five POST pieces; `level4`: the four files students copy). New tests: `tests/test_search_api.py`, `tests/test_meaning_search.py`, `tests/test_meaning_api.py`. **114 tests** in all (`pytest -q`). Run the job with `python -m scripts.embed_products` in a terminal where `GEMINI_API_KEY` is set. Never put the key in a file.

> **The class "OAuth 2.0 in ShopNest" changed this project.** The catalog no longer calls the user service for each request. `app/core/security.py` reads the key list of the user service with `PyJWKClient` and checks the token itself (signature, `iss`, `aud`, `exp`, and a `role` claim). `AuthClient`, its tests and `AUTH_SERVICE_URL` are gone. New settings: `AUTH_JWKS_URL`, `AUTH_ISSUER`, `AUTH_AUDIENCE` (all have defaults). New tests: `tests/test_token_check.py` (17, with `tests/token_helpers.py`, a small web server that plays the key list) and `tests/test_role_claim.py` (1). 96 tests in all.

# ShopNest catalog service: the end of Class 17

The catalog service with a real test suite: mocks, a pretend internet, tests on the real MySQL, a coverage floor and a CI file. Run on 12 Nov 2026 with Python 3.14.5, FastAPI 0.148.0, SQLAlchemy 2.1.5, Pydantic 2.14.1, MySQL 8.4.11, pytest 9.2.0, pytest-asyncio 1.4.1.post1, pytest-mock 3.17.0, respx 0.23.1, pytest-cov 7.1.0 (coverage 7.17.3). **85 tests pass** (`pytest -q`).

## What changed since the end of Class 16

| File | Change |
|---|---|
| `requirements-dev.txt` | new: the tools for tests (`-r requirements.txt`, pytest, pytest-asyncio, pytest-cov, pytest-mock, respx) |
| `pytest.ini` | `asyncio_mode = auto`, the loop scope, the marker `db` |
| `tests/test_product_service.py` | new: 3 tests of the service with `create_autospec` mocks |
| `tests/test_groq.py`, `tests/test_pitch_route.py` | new: Groq with `respx` (what we send, what if it fails, the whole route) |
| `app/services/ai_service.py` | **fix:** `prompt_for()`: a missing category or description is no longer sent as the word `None` |
| `tests/test_products_api_mock.py` | new: the API with a pretend service (403, 401, 201, 422, 404) |
| `tests/conftest.py` | new: the test database (rebuilt by our own migrations), the guard, the in-process client |
| `tests/test_products_real_db.py` | new: 9 tests on the real MySQL |
| `app/schemas/product.py` | **fix:** `price` has at most 2 decimals (`decimal_places=2`). Before, POST answered `9.999` and the next GET `10.00` |
| `tests/test_product_schema.py` | new: the same rule at the smallest size |
| `tests/test_supplier.py` | new: the checklist for the agent step, written by hand |
| `.github/workflows/tests.yml` | new: the tests on every push, with a MySQL service |
| `.gitignore`, `AGENTS.md` | report files ignored; four new rules for the agent |
| `homework/` | the answers to the homework of this class (red on purpose, see its README) |

## Run it

```bash
pip install -r requirements-dev.txt
pytest -q                                                 # 85 passed. MySQL must be running (9 tests use it)
pytest -q -m "not db"                                     # 76 passed in about 0.3 seconds: no MySQL needed
pytest -q --cov=app --cov-report=term-missing:skip-covered --cov-fail-under=95     # 98 percent
pytest -q --cov=app --cov-report=html                     # open htmlcov/index.html
```

The tests that use MySQL make the database `<your database>_test` (for example `shopnest_test`), build it with `alembic upgrade head`, and delete every row in it before each test. They never touch the real database: the `engine` fixture asks MySQL which database it is on, and stops unless the name ends with `_test`.

## The numbers in the class

- Coverage: 76 percent at the start (41 tests), 89 percent with the tests of the class (76 tests), 98 percent with the agent step (85 tests). Branch coverage at the end: 97 percent.
- Seconds on one laptop: 85 tests in about 1.4 s. The 9 tests on MySQL take 1.2 s, and 1 s of it builds the test database once. Without them: 76 tests in 0.3 s.
- Not run: the CI file on GitHub (the same commands ran in a fresh clone with no `.env`), Python 3.12 (the version in the CI file), Windows, and an agent writing the tests.

`../../_tools/class17_verify/` holds the checks and the logs.
