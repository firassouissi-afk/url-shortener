"""SQLite-backed URL shortener API."""

from __future__ import annotations

import secrets
import sqlite3
from pathlib import Path
from urllib.parse import urlparse


class URLStore:
    """Persist short URL mappings and click statistics."""

    def __init__(self, path: Path):
        self.path = path
        with sqlite3.connect(path) as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS links "
                "(code TEXT PRIMARY KEY, url TEXT NOT NULL, clicks INTEGER NOT NULL DEFAULT 0)"
            )

    def create(self, url: str) -> str:
        """Validate and store a URL, returning a random short code."""
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("URL must be an absolute http or https address.")
        code = secrets.token_urlsafe(5)
        with sqlite3.connect(self.path) as connection:
            connection.execute("INSERT INTO links(code, url) VALUES (?, ?)", (code, url))
        return code

    def resolve(self, code: str) -> str | None:
        """Return the destination and atomically increment its click count."""
        with sqlite3.connect(self.path) as connection:
            row = connection.execute(
                "SELECT url FROM links WHERE code = ?", (code,)
            ).fetchone()
            if row is None:
                return None
            connection.execute("UPDATE links SET clicks = clicks + 1 WHERE code = ?", (code,))
        return row[0]

    def clicks(self, code: str) -> int | None:
        """Return a code's click count, or None if it does not exist."""
        with sqlite3.connect(self.path) as connection:
            row = connection.execute(
                "SELECT clicks FROM links WHERE code = ?", (code,)
            ).fetchone()
        return row[0] if row else None


def create_app(database: Path = Path("urls.sqlite3")):
    """Build the FastAPI application."""
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import RedirectResponse
    from pydantic import BaseModel

    class URLInput(BaseModel):
        url: str

    store = URLStore(database)
    app = FastAPI(title="URL Shortener")

    @app.post("/shorten")
    def shorten(payload: URLInput) -> dict[str, str]:
        try:
            code = store.create(payload.url)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        return {"code": code, "path": f"/r/{code}"}

    @app.get("/r/{code}")
    def redirect(code: str):
        destination = store.resolve(code)
        if destination is None:
            raise HTTPException(status_code=404, detail="Short code not found.")
        return RedirectResponse(destination, status_code=307)

    @app.get("/stats/{code}")
    def stats(code: str) -> dict[str, int]:
        count = store.clicks(code)
        if count is None:
            raise HTTPException(status_code=404, detail="Short code not found.")
        return {"clicks": count}

    return app


def main() -> None:
    """Start the local API server."""
    import uvicorn

    uvicorn.run(create_app(), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
