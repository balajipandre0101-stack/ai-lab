"""Day 15 - Activity 3: Multi-agent supervisor using LangGraph."""

import ast
import operator
import sys
from pathlib import Path
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from rank_bm25 import BM25Okapi  # noqa: E402
from sentence_transformers import CrossEncoder  # noqa: E402

from src.ai_lab import day13_hybrid_reranking as rag  # noqa: E402


# Shared state between supervisor and workers
class AgentState(TypedDict):
    prompt: str
    selected_worker: str
    result: str
    routing_log: list


# Safe arithmetic operations: no eval()
OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}

# Cache RAG components so they are initialized only once.
RAG_COMPONENTS = None


def get_rag_components():
    """Initialize and reuse the Day 13 hybrid retrieval components."""

    global RAG_COMPONENTS

    if RAG_COMPONENTS is None:
        print("Initializing Day 13 RAG components...")

        documents = rag.load_documents()

        if not documents:
            raise FileNotFoundError("No policy documents found.")

        embeddings = rag.generate_embeddings(
            [document["text"] for document in documents]
        )

        tokenized_corpus = [rag.tokenize(document["text"]) for document in documents]

        bm25 = BM25Okapi(tokenized_corpus)
        cross_encoder = CrossEncoder(rag.RERANKER_MODEL)

        RAG_COMPONENTS = (
            documents,
            embeddings,
            bm25,
            cross_encoder,
        )

        print(f"Loaded {len(documents)} policy documents.")

    return RAG_COMPONENTS


def calculate(expression):
    """Evaluate basic arithmetic expressions safely."""

    def evaluate(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
            left = evaluate(node.left)
            right = evaluate(node.right)
            return OPERATIONS[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = evaluate(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value

        raise ValueError("Unsupported arithmetic expression")

    tree = ast.parse(expression, mode="eval")
    return evaluate(tree.body)


def supervisor(state: AgentState):
    """Choose the correct worker based on the request."""

    prompt = state["prompt"].lower()

    math_keywords = [
        "calculate",
        "sum",
        "multiply",
        "divide",
        "subtract",
        "plus",
        "minus",
        "times",
        "what is 2",
        "what is 5",
    ]

    if any(keyword in prompt for keyword in math_keywords):
        worker = "math"
    else:
        worker = "research"

    log = state.get("routing_log", [])
    log.append(f"Supervisor selected: {worker}")

    return {
        "selected_worker": worker,
        "routing_log": log,
    }


def research_worker(state: AgentState):
    """Research questions using Day 13 hybrid RAG retrieval."""

    prompt = state["prompt"]

    documents, embeddings, bm25, cross_encoder = get_rag_components()

    vector_results = rag.vector_search(prompt, documents, embeddings)

    bm25_results = rag.bm25_search(prompt, documents, bm25)

    combined_results = rag.reciprocal_rank_fusion(vector_results, bm25_results)

    final_results = rag.rerank(prompt, combined_results, cross_encoder)

    lines = ["Research results from Day 13 hybrid retrieval:"]

    for rank, (document, score) in enumerate(final_results[:3], start=1):
        lines.append(f"{rank}. {document['source']} | Score: {score:.4f}")
        lines.append(document["text"][:300].replace("\n", " "))

    result = "\n".join(lines)

    log = state.get("routing_log", [])
    log.append("Research worker executed Day 13 hybrid RAG retrieval")

    return {
        "result": result,
        "routing_log": log,
    }


def math_worker(state: AgentState):
    """Handle basic arithmetic questions."""

    prompt = state["prompt"]

    # Extract a basic arithmetic expression from the prompt.
    import re

    match = re.search(
        r"(-?\d+(?:\.\d+)?\s*[\+\-\*/]\s*-?\d+(?:\.\d+)?(?:\s*[\+\-\*/]\s*-?\d+(?:\.\d+)?)*)",
        prompt,
    )

    if not match:
        result = "Math worker could not identify an arithmetic expression."
    else:
        try:
            answer = calculate(match.group(1))
            result = f"Calculation: {match.group(1)} = {answer}"
        except (ValueError, ZeroDivisionError, SyntaxError):
            result = "Math worker could not safely calculate the expression."

    log = state.get("routing_log", [])
    log.append("Math worker executed")

    return {
        "result": result,
        "routing_log": log,
    }


def route_worker(state: AgentState):
    """Route supervisor decisions to the selected worker."""

    if state["selected_worker"] == "math":
        return "math_worker"

    return "research_worker"


# Build LangGraph
builder = StateGraph(AgentState)

builder.add_node("supervisor", supervisor)
builder.add_node("research_worker", research_worker)
builder.add_node("math_worker", math_worker)

builder.add_edge(START, "supervisor")

builder.add_conditional_edges(
    "supervisor",
    route_worker,
    {
        "research_worker": "research_worker",
        "math_worker": "math_worker",
    },
)

builder.add_edge("research_worker", END)
builder.add_edge("math_worker", END)

agent = builder.compile()


def run_scenario(prompt):
    """Run one request through the multi-agent workflow."""

    initial_state = {
        "prompt": prompt,
        "selected_worker": "",
        "result": "",
        "routing_log": [],
    }

    return agent.invoke(initial_state)


if __name__ == "__main__":
    scenarios = [
        "How can I recover a locked account?",
        "Calculate 25 * 4",
        "What is the password reset policy?",
    ]

    print("=== MULTI-AGENT SUPERVISOR TEST ===")

    for number, prompt in enumerate(scenarios, start=1):
        print(f"\nScenario {number}: {prompt}")

        output = run_scenario(prompt)

        print("Selected worker:", output["selected_worker"])
        print("Result:", output["result"])
        print("Routing log:", output["routing_log"])
