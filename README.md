# thai-engineering-rag-assistant

Lightweight FastAPI RAG-style assistant for a local Thai engineering knowledge base.

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Pattarabordee/thai-engineering-rag-assistant)

This project stays intentionally simple:
1. load markdown documents from `knowledge_base/`
2. split text into retrieval chunks
3. rank chunks with TF-IDF cosine similarity
4. answer from retrieved excerpts with citations

There is no database, no external API dependency, and no required secret for this version.

## Current app flow

The application entrypoint is [app/main.py](/D:/thai-engineering-rag-assistant/thai-engineering-rag-assistant/app/main.py).

- On startup, the app reads all `*.md` files from `knowledge_base/`
- It builds a TF-IDF matrix in memory
- `GET /` serves a lightweight browser chat UI
- `GET /health` returns a simple readiness payload
- `POST /ask` accepts a JSON question payload and returns an answer plus citations

Because the knowledge base is bundled in the repository, the app is suitable for stateless deployment on Render and can also run on Vercel as a lightweight fallback.

## Project structure

```text
.
|-- app/
|   |-- __init__.py
|   `-- main.py
|-- api/
|   `-- index.py
|-- frontend/
|   `-- index.html
|-- knowledge_base/
|-- requirements.txt
|-- render.yaml
|-- vercel.json
`-- README.md
```

## Local development

Recommended Python version: `3.11.11` (also recorded in [`.python-version`](/D:/thai-engineering-rag-assistant/thai-engineering-rag-assistant/.python-version)).

### Run locally

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/health`

The root URL now provides a simple chat interface that calls the existing `/ask` endpoint.

## API usage

### Health check

Request:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "chunks": 7
}
```

The `chunks` count reflects the current number of indexed text chunks and may change if the markdown files in `knowledge_base/` change.

### Ask endpoint

Request:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"What should an engineer check before energizing a transformer after maintenance?\",\"top_k\":3}"
```

Example payload:

```json
{
  "question": "What should an engineer check before energizing a transformer after maintenance?",
  "top_k": 3
}
```

Response shape:

```json
{
  "answer": "Grounded answer text assembled from retrieved chunks.",
  "citations": [
    {
      "source": "transformer_maintenance.md",
      "chunk_id": 1,
      "score": 0.42
    }
  ]
}
```

## GitHub publishing

If this folder is not already connected to Git, initialize and push it:

```bash
git init
git add .
git commit -m "Prepare FastAPI app for deployment"
git branch -M main
git remote add origin https://github.com/<your-username>/thai-engineering-rag-assistant.git
git push -u origin main
```

## Render deployment

Render is the primary deployment path for this project.

### Included Render config

The repository includes [render.yaml](/D:/thai-engineering-rag-assistant/thai-engineering-rag-assistant/render.yaml) with:

- Python version pinned to `3.11.11`
- build command: `pip install -r requirements.txt`
- start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- health check path: `/health`

### Deploy from GitHub on Render

1. Push this repository to GitHub.
2. In Render, choose `New +` -> `Blueprint`.
3. Select the GitHub repository.
4. Render will detect [render.yaml](/D:/thai-engineering-rag-assistant/thai-engineering-rag-assistant/render.yaml).
5. Create the service and wait for the first deploy.

### Manual Render settings

If you prefer creating the service manually instead of using Blueprint:

- Runtime: `Python`
- Build Command: `pip install -r requirements.txt`
- Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health Check Path: `/health`

No environment variables are required for this version.

### Test the Render deployment

Replace `<your-render-url>` with your deployed URL:

```bash
curl https://<your-render-url>/health
```

```bash
curl -X POST https://<your-render-url>/ask \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"How often should feeder inspection be documented?\",\"top_k\":3}"
```

## Vercel deployment

Vercel is included as a secondary deployment option. For a FastAPI app like this, Render is the more straightforward fit because it runs a long-lived ASGI server directly.

The repository includes [vercel.json](/D:/thai-engineering-rag-assistant/thai-engineering-rag-assistant/vercel.json) and a tiny adapter at [api/index.py](/D:/thai-engineering-rag-assistant/thai-engineering-rag-assistant/api/index.py), which forwards requests to the existing FastAPI app in [app/main.py](/D:/thai-engineering-rag-assistant/thai-engineering-rag-assistant/app/main.py).

### Deploy on Vercel

1. Push the repository to GitHub.
2. Import the repo into Vercel.
3. Keep the default project settings.
4. Deploy.

No environment variables are required for this version.

### Test the Vercel deployment

```bash
curl https://<your-vercel-url>/health
```

```bash
curl -X POST https://<your-vercel-url>/ask \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"What grounding checks are recommended before energization?\",\"top_k\":3}"
```

## Deployment assumptions

- The repository always includes the `knowledge_base/` markdown files
- The app can keep all retrieval data in memory during startup
- Stateless hosting is sufficient because there is no database
- `app.main:app` remains the production import path
- There are no secrets or paid APIs required in the current version

## Portfolio note

This repository is intentionally small and interview-friendly: it demonstrates retrieval, grounded answers, API design, and deployability without adding unnecessary infrastructure.
