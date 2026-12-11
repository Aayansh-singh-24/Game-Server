# Game Server

FastAPI service for user authentication and durable matchmaking assignment intake.

## Configuration

Copy `src/game_server/.env.example` to `src/game_server/.env` for local development, then set database URLs and replace both secret placeholders with independent random values of at least 32 bytes. Keep `.env` out of version control. Production deployments should provide these values through their secret manager.

The service accepts only HS256 JWTs. Access tokens can be configured for 1 to 1,440 minutes. `MATCHMAKING_WEBHOOK_TOKEN` may be omitted when the internal handoff route is unused; that route returns `503` until the token is configured.

## Database schema

Apply schema changes explicitly before deploying the application:

```powershell
uv run alembic upgrade head
```

Alembic reads `POSTGRES_DATABASE_URL` from the same settings as the application. The service checks database connectivity at startup but does not create or alter tables automatically. Review each new migration before applying it, and take a database backup before production migrations that may remove or rewrite data.

## Run locally

```powershell
uv sync
uv run fastapi dev src/game_server/main.py
```
