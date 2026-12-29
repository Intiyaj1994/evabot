# Debugging Log

## Bug 1: App would not start
**Date:** 18 Dec 2026
**Command:** `uvicorn app.main:app --reload` (run from EVABOT)
**Error:** `ModuleNotFoundError: No module named 'app'`
**What I checked:** Listed the folders with `ls`. The `app/` folder was not inside EVABOT.
**Cause:** I had created `app/`, `tests/` and `.venv` in `WEEK_1` instead of `WEEK_1/EVABOT`, so Python could not find the `app` package.
**Fix:** Ran the app from the folder that contained `app/`, and later moved all project files into EVABOT with `mv`.
**Lesson:** Check `pwd` and `ls` before running, because the app must be started from the project root.

## Bug 2: Tests failed to load
**Date:** 18 Dec 2026
**Command:** `pytest -v` (in a second terminal)
**Error:** `KeyError: 'DATABASE_URL'`
**What I checked:** The traceback pointed to `os.environ["DATABASE_URL"]` in `app/data.py`.
**Cause:** I had used `export` in my first terminal only. Environment variables do not carry over to a new terminal.
**Fix:** Exported the variable again, then moved it into a `.env` file loaded with `python-dotenv` (and added `.env` to `.gitignore`).
**Lesson:** Keep config in `.env` so every terminal and test run gets it, and never commit secrets.

## Bug 3: Server would not restart
**Date:** 18 Dec 2026
**Command:** `uvicorn app.main:app --reload`
**Error:** `[Errno 98] Address already in use`
**What I checked:** Another terminal still had the old server running.
**Cause:** Port 8000 was already taken by the earlier uvicorn process.
**Fix:** Stopped the old server with Ctrl+C (or `pkill -f "uvicorn app.main:app"`), then started it again.
**Lesson:** Stop old servers before starting new ones, or use `--port 8001`.

## Extra: database connection string
My password contains `@`, which breaks the URL format. I encoded it as `%40` in `DATABASE_URL`.