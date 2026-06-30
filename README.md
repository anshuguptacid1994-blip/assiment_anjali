# Document Access Grant Service

## Setup

1. Install dependencies:
   ```bash
   py -3 -m pip install -e .
   ```
2. Start PostgreSQL:
   ```bash
   docker compose up -d db
   ```
3. Run migrations and start the API:
   ```bash
   alembic upgrade head
   uvicorn app.main:app --reload
   ```

## Testing

```bash
pytest -q
```
