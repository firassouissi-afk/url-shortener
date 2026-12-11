# URL Shortener

A small FastAPI service that stores short codes in SQLite, redirects to saved URLs, and tracks clicks.

## Features

- Create short codes via JSON API
- Redirect endpoint and click counter
- Interactive OpenAPI docs at `/docs`

## Tech stack

Python 3.10+, FastAPI, Uvicorn, SQLite.

## Installation

```console
python -m pip install -r requirements.txt
```

## Usage

```console
python main.py
```

The service binds only to `127.0.0.1:8000`. Open `http://127.0.0.1:8000/docs` to try the endpoints.

POST `{"url":"https://example.com"}` to `http://127.0.0.1:8000/shorten`, then visit the returned `/r/{code}` URL.

## How it works

Codes are generated with cryptographic randomness and stored with their destination and click count in SQLite. Redirects increment the count before returning an HTTP redirect.

## Project structure

```text
09-url-shortener/
├── main.py
└── tests/
    └── test_shortener.py
```

## Running the tests

```console
python -m pytest
```

## Possible improvements

- Add custom aliases and expiration dates
- Add rate limiting and per-user analytics

## License (MIT)

See [LICENSE](LICENSE).
