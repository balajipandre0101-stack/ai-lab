# Day 18 – LLMOps Lifecycle Mapping

## 1. Development
- Built the RAG application using Python and FastAPI.
- Used Ollama for local LLM inference.
- Used ChromaDB for vector storage and retrieval.
- Maintained application dependencies using uv.

## 2. Testing and Evaluation
- Added API tests using pytest.
- Validated authentication, input validation, health checks, and rate limiting.
- Ran existing project tests alongside Day 18 tests.
- Used Ruff for code quality and lint validation.

## 3. Deployment
- Created a Dockerfile for containerizing the API.
- Built and ran the Docker image locally.
- Exposed the API through port 8000.
- Configured runtime settings using environment variables.

## 4. Reliability
- Implemented retry logic with exponential backoff and jitter.
- Added primary and fallback LLM model handling.
- Implemented a circuit breaker.
- Added request rate limiting.
- Added API authentication and error handling.

## 5. Continuous Integration
- Configured GitHub Actions for automated testing and linting.
- Added a Docker image build job.
- Verified that both CI jobs passed successfully.

## 6. Monitoring and Operations
- Added application logging and health endpoint checks.
- Documented service validation and operational evidence.
- Identified production improvements such as centralized logging,
  distributed rate limiting, and external monitoring.

## 7. Continuous Improvement
- Review API failures and latency.
- Evaluate answer quality and retrieval accuracy.
- Improve prompts, retrieval, and model selection based on evaluation results.
- Re-run automated tests before future deployments.
