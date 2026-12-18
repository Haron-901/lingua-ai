# LinguaAI

LinguaAI is a modular AI-taught language learning platform for Arabic and English native speakers.

## Development

### Backend

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Health check: `http://localhost:8000/api/health`

Provider status: `http://localhost:8000/api/providers/status`

Copy `.env.example` to `.env` and add one or more provider keys. Provider order and
task model mappings are configured in `backend/config/providers.yaml`. Without a
configured provider, the router uses its offline mock response.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:5173`.

### Docker Compose

Copy `.env.example` to `.env`, then run:

```bash
docker compose up --build
```

## Validation

```bash
cd backend && ruff check . && pytest
cd ../frontend && npm run lint && npm test && npm run build
```

