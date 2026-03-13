# Break / Fix Log

## 9.1 Scenario A: Semantic Index Mismatch
* **Inject:** Changed the embedding model in `search.py` from `all-MiniLM-L6-v2` (384 dimensions) to a dummy model name with a different assumed dimension, without deleting or rebuilding `data/index/vector/hnsw_index.bin`.
* **Expected:** The FastAPI server should either crash on startup or return invalid results because the pre-compiled HNSW binary expects 384 dimensions, but the new model outputs a different size.
* **Observed:** `hnswlib` threw a low-level C++ runtime error during the `index.load_index()` call, causing Uvicorn to crash completely.
* **Fix:** Added startup validation in `backend/app/search.py`. The `Searcher` class now explicitly wraps the vector index loading in a `try/except` block. If it fails to load or the dimensions are mismatched, it blocks startup and raises a clear `RuntimeError("Semantic index mismatch: Please rebuild the vector index via index.py")`.

## 9.2 Scenario B: Schema Migration Break
* **Inject:** Manually added a new feature requirement for a `user_id` column in the SQLite `logs` table, but skipped writing a database migration script. Restarted the server.
* **Expected:** The `POST /search` API endpoint fails to write to the telemetry database because the `INSERT` SQL statement references a column that doesn't exist in the v1 schema, causing the dashboard to break.
* **Observed:** FastAPI returned a 500 Internal Server Error during search due to an `sqlite3.OperationalError: no such column: user_id`.
* **Fix:** Implemented a lightweight, native migration strategy in `backend/app/main.py`. During the `init_db()` phase, the system now uses a `try/except` block to execute an `ALTER TABLE logs ADD COLUMN user_id TEXT` statement. If the column already exists, it silently catches the `OperationalError` and proceeds, successfully migrating v1 databases to v2 without heavy ORM tools like Alembic.

## 9.3 Scenario C: Hybrid Scoring Regression
* **Inject:** Removed the safety fallback in the Min-Max normalization function `(score - min_val) / (max_val - min_val)` within `search.py` and submitted a query where all returned documents had the exact same BM25 score (e.g., a query that matches nothing, or matches everything equally).
* **Expected:** A `ZeroDivisionError` because `max_val` and `min_val` are identical, resulting in `NaN` scores and completely breaking the frontend ranking.
* **Observed:** Python threw a `ZeroDivisionError`, returning HTTP 500 to the frontend and causing the React UI to render empty cards. The evaluation harness also failed.
* **Fix:** Added a conditional fallback: `if max_val == min_val: return 1.0` (or 0.0) to safely handle uniform score distributions. To prevent future regressions, added `test_hybrid_scoring_regression()` to `backend/tests/test_api.py` to ensure queries generating identical scores do not produce `NaN` or 500 errors.