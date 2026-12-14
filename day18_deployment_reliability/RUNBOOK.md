# Day 18 – AI RAG Service Operational Runbook

## 1. Prerequisites
- Python 3.12 and uv
- Docker
- Ollama
- Models: llama3.2:3b, llama3.2:1b, nomic-embed-text:latest

## 2. Start Ollama
Check installed models:

```bash
ollama list
```

If Ollama is not running:

```bash
ollama serve
```

## 3. Start API Locally

From the repository root:

```bash
cd ~/Desktop/ai-lab
source .venv/bin/activate
export PYTHONPATH=.:src
export API_KEY=day18-lab-secret-2026
uvicorn app.main:app --app-dir day18_deployment_reliability --host 0.0.0.0 --port 8000
```

## 4. Docker Deployment

Build:

```bash
sudo docker build -f day18_deployment_reliability/Dockerfile -t ai-lab-rag:day18 .
```

Run:

```bash
sudo docker run --rm --name ai-lab-rag-day18 --network host -e OLLAMA_URL=http://localhost:11434 -e API_KEY=day18-lab-secret-2026 ai-lab-rag:day18
```

## 5. Health Check

```bash
curl -i http://127.0.0.1:8000/health
```

Expected: HTTP 200 and healthy status.

## 6. Ask Endpoint

Send a POST request to `/ask` with a JSON question and the `X-API-Key` header.

## 7. Stop Service

Press Ctrl+C in the terminal running the service.

## 8. Troubleshooting
- **401:** Verify API_KEY and X-API-Key.
- **429:** Wait for the rate-limit window to expire.
- **503:** Check Ollama, model availability, application logs and circuit-breaker recovery.
- **Docker connectivity:** Verify host networking and Ollama availability.

## 9. Production Considerations

This is a learning deployment, not fully production-hardened.

Before production use:
- Use a secrets manager.
- Use distributed rate limiting.
- Configure TLS and access controls.
- Add centralized logs, metrics, tracing and alerting.
- Back up vector storage.
- Evaluate answer quality and fallback behavior.

## 10. Validation
- API health and authentication tested.
- Rate limiting and circuit breaker tested.
- Docker image built and container executed.
- GitHub Actions test-and-lint passed.
- GitHub Actions Docker build passed.