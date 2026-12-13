
# AI Engineering Lab

A hands-on learning repository covering Python, Machine Learning, LLM applications, Retrieval-Augmented Generation (RAG), AI agents, MCP, evaluation, security, and LLMOps.

## Environment

- Ubuntu Linux
- Python 3.12
- uv for Python dependency management
- Ollama for local LLM inference
- ChromaDB for vector storage

## Topics Covered

- Python engineering and Machine Learning fundamentals
- Model training, evaluation, and cross-validation
- LLM structured output and prompt engineering
- RAG, embeddings, hybrid retrieval, and reranking
- AI agent development with LangGraph
- Model Context Protocol (MCP)
- Agent and LLM evaluation
- Prompt injection testing and security guardrails
- LLMOps tracing, caching, model routing, and optimization
- GitHub Actions quality-gate workflow

## Project Structure

- `src/ai_lab/` - Python learning and ML projects
- `data/` - Learning datasets and policy documents
- `day14_agent_development/` - Agent development
- `day15_mcp_memory_multiagent/` - MCP, memory, and multi-agent work
- `day16_evaluation_security/` - Evaluation and security
- `day17_llmops/` - LLMOps mini-project and evidence
- `.github/workflows/` - GitHub Actions workflows

## Running the Project

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Run the Day 17 quality gate:

```bash
python day17_llmops/mini_project_2/evaluation/quality_gate.py
```

## Notes

This repository contains hands-on learning projects. Some workflows use local Ollama models and locally generated data. Credentials, virtual environments, and generated model/database files should not be committed.
