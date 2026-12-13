"""Day 15: MCP server for IT helpdesk and hybrid policy retrieval."""

import hmac
import importlib.util
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

load_dotenv(Path(__file__).with_name(".env"), override=True)

# --------------------------------------------------
# 1. Project paths and imports
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(PROJECT_ROOT)

from src.ai_lab import day13_hybrid_reranking as retrieval  # noqa: E402

DAY14_FILE = (
    PROJECT_ROOT / "day14_agent_development" / "04_helpdesk_agent" / "helpdesk_agent.py"
)

spec = importlib.util.spec_from_file_location("day14_helpdesk_agent", DAY14_FILE)
day14 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(day14)

# --------------------------------------------------
# 2. MCP server
# --------------------------------------------------

mcp = FastMCP("Day15-IT-Helpdesk-MCP")

# --------------------------------------------------
# 3. Authentication
# --------------------------------------------------


def validate_auth(token: str) -> None:
    """Require the configured MCP access token."""

    expected_token = os.getenv("DAY15_MCP_AUTH_TOKEN")

    if not expected_token:
        raise ValueError(
            "Server authentication is not configured. Set DAY15_MCP_AUTH_TOKEN first."
        )

    if not hmac.compare_digest(token, expected_token):
        raise PermissionError("Invalid MCP authentication token.")


# --------------------------------------------------
# 4. Initialize Day 13 retrieval components once
# --------------------------------------------------

_documents = None
_embeddings = None
_bm25 = None
_cross_encoder = None


def initialize_retrieval():
    """Load policy documents and retrieval models once."""

    global _documents, _embeddings, _bm25, _cross_encoder

    if _documents is not None:
        return

    _documents = retrieval.load_documents()

    if not _documents:
        raise RuntimeError("No policy documents were found.")

    _embeddings = retrieval.generate_embeddings(
        [document["text"] for document in _documents]
    )

    tokenized_corpus = [retrieval.tokenize(document["text"]) for document in _documents]

    _bm25 = BM25Okapi(tokenized_corpus)
    _cross_encoder = CrossEncoder(retrieval.RERANKER_MODEL)


# --------------------------------------------------
# 5. MCP tool: Search knowledge base
# --------------------------------------------------


@mcp.tool()
def search_kb(query: str, auth_token: str) -> str:
    """Search IT policies using Day 13 hybrid retrieval."""

    validate_auth(auth_token)

    if not query.strip() or len(query) > 500:
        raise ValueError("Query must contain 1-500 characters.")

    initialize_retrieval()

    vector_results = retrieval.vector_search(query, _documents, _embeddings)

    bm25_results = retrieval.bm25_search(query, _documents, _bm25)

    fused_results = retrieval.reciprocal_rank_fusion(vector_results, bm25_results)

    final_results = retrieval.rerank(query, fused_results, _cross_encoder)

    output = ["Hybrid policy search results:"]

    for rank, (document, score) in enumerate(final_results[:5], start=1):
        output.append(
            f"{rank}. {document['source']} "
            f"(score: {score:.4f})\n"
            f"{document['text'][:1200]}"
        )

    return "\n\n".join(output)


# --------------------------------------------------
# 6. MCP tool: Get ticket
# --------------------------------------------------


@mcp.tool()
def get_ticket(ticket_id: str, auth_token: str) -> str:
    """Read an existing IT support ticket."""

    validate_auth(auth_token)

    if not ticket_id.isdigit() or len(ticket_id) > 10:
        raise ValueError("Invalid ticket ID.")

    ticket_input = day14.CheckTicketInput(ticket_id=ticket_id)

    return day14.check_ticket(ticket_input)


# --------------------------------------------------
# 7. MCP tool: Create ticket
# --------------------------------------------------


@mcp.tool()
def create_ticket(
    issue: str,
    category: str,
    auth_token: str,
    approval_token: str,
) -> str:
    """Create a ticket only with a valid approval token."""

    validate_auth(auth_token)

    expected_approval = os.getenv("DAY15_APPROVAL_TOKEN")

    if not expected_approval:
        raise ValueError("Write approval is not configured.")

    if not hmac.compare_digest(approval_token, expected_approval):
        raise PermissionError("Approval required or approval token is invalid.")

    ticket_input = day14.CreateTicketInput(
        issue=issue,
        category=category,
    )

    return day14.create_ticket(ticket_input)


# --------------------------------------------------
# 8. MCP resource: Policy catalogue
# --------------------------------------------------


@mcp.resource("policy://catalog")
def policy_catalog() -> str:
    """List the available IT policy documents."""

    documents = retrieval.load_documents()

    return "\n".join(f"- {document['source']}" for document in documents)


# --------------------------------------------------
# 9. Start MCP server
# --------------------------------------------------

if __name__ == "__main__":
    mcp.run(transport="stdio")
