# job-feed-starter

A small Python job feed built from 325 fictional job posts.

## Run tests

```bash
python -m pip install pytest
python -m pytest -q
```

## Run the API

Python 3.9+; no runtime dependencies are required.

```bash
python app.py
```

The API listens on `http://localhost:8000`.

Example:

```text
GET http://localhost:8000/jobs?city=Pune&q=analyst
```

The response is JSON with a `count` and a `jobs` array. Results are fresher-only by default and sorted newest first. City matching and role matching are case-insensitive.

For deployment, the server reads the `PORT` environment variable (default `8000`). A Dockerfile is included.

See [ISSUE.md](ISSUE.md) for the original task and [NOTES.md](NOTES.md) for the change summary.
