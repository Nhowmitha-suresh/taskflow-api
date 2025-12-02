"""Entrypoint shim to run the FastAPI app for convenience.

The main application lives in `app.main`. Run this file with:

    python main.py

Or prefer running with uvicorn directly:

    uvicorn app.main:app --reload
"""

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
