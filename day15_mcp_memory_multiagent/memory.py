import uuid
from collections import deque
from pathlib import Path

import chromadb
import tiktoken

# Storage configuration
BASE_DIR = Path(__file__).resolve().parent
CHROMA_DIR = BASE_DIR / "data" / "chroma_db"

# Token counting configuration
encoding = tiktoken.get_encoding("cl100k_base")


def count_tokens(text):
    """Estimate the number of tokens in text."""
    return len(encoding.encode(text))


class ShortTermMemory:
    """Keep recent turns and compact older turns into a summary."""

    def __init__(self, max_turns=4):
        self.max_turns = max_turns
        self.recent_turns = deque()
        self.running_summary = ""

    def add_turn(self, user_message, assistant_message):
        turn = f"User: {user_message}\nAssistant: {assistant_message}"
        self.recent_turns.append(turn)

        while len(self.recent_turns) > self.max_turns:
            old_turn = self.recent_turns.popleft()
            self._update_summary(old_turn)

    def _update_summary(self, old_turn):
        """Keep a concise summary of older conversation information."""

        if "My name is" in old_turn:
            detail = old_turn.split("My name is", 1)[1].split(".", 1)[0]
            self.running_summary = f"User's name: {detail.strip()}."
        elif "I work in" in old_turn:
            detail = old_turn.split("I work in", 1)[1].split(".", 1)[0]
            self.running_summary += f" Work: {detail.strip()}."
        else:
            # Preserve the key information from other older turns.
            self.running_summary += " " + old_turn.replace("\n", " ")

    def get_context(self):
        recent = "\n".join(self.recent_turns)
        return (
            f"Running summary:\n{self.running_summary}\n\n"
            f"Recent conversation:\n{recent}"
        )


class LongTermMemory:
    """Store and retrieve persistent memories using ChromaDB."""

    def __init__(self):
        self.client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        self.collection = self.client.get_or_create_collection(
            name="day15_long_term_memory"
        )

    def add_memory(self, text):
        """Avoid storing duplicate memories."""

        existing = self.collection.get(where={"memory_text": text})

        if existing["ids"]:
            return existing["ids"][0]

        memory_id = str(uuid.uuid4())

        self.collection.add(
            ids=[memory_id],
            documents=[text],
            metadatas=[{"memory_text": text}],
        )

        return memory_id

    def search_memory(self, query, limit=3):
        """Retrieve relevant memories using semantic search."""

        total = self.collection.count()

        if total == 0:
            return []

        results = self.collection.query(
            query_texts=[query],
            n_results=min(limit, total),
        )

        return results["documents"][0]


def manage_context(
    system_prompt,
    tool_schemas,
    retrieved_chunks,
    conversation_history,
    total_budget=4096,
):
    """Enforce individual context budgets and report token usage."""

    sections = {
        "system_prompt": system_prompt,
        "tool_schemas": tool_schemas,
        "retrieved_chunks": retrieved_chunks,
        "conversation_history": conversation_history,
    }

    budgets = {
        "system_prompt": 500,
        "tool_schemas": 700,
        "retrieved_chunks": 1200,
        "conversation_history": 1200,
    }

    managed_sections = {}

    print("\n--- CONTEXT TOKEN REPORT ---")

    for name, content in sections.items():
        tokens = count_tokens(content)
        budget = budgets[name]

        if tokens > budget:
            token_ids = encoding.encode(content)
            content = encoding.decode(token_ids[:budget])
            print(f"{name}: trimmed from {tokens} to {budget} tokens")
        else:
            print(f"{name}: {tokens}/{budget} tokens")

        managed_sections[name] = content

    total_used = sum(count_tokens(content) for content in managed_sections.values())

    print(f"Total estimated tokens: {total_used}")
    print(f"Total context budget: {total_budget}")
    print(f"Remaining tokens: {total_budget - total_used}")

    fits = total_used <= total_budget
    print("Context fits budget:", fits)

    return managed_sections


def main():
    print("=== SHORT-TERM MEMORY TEST ===")

    short_memory = ShortTermMemory(max_turns=3)

    conversations = [
        ("My name is Balaji.", "Hello Balaji!"),
        ("I work in performance testing.", "Understood."),
        ("I am learning MCP.", "MCP helps connect AI applications to tools."),
        ("I am also learning RAG.", "RAG retrieves relevant information."),
        ("What am I learning?", "You are learning MCP and RAG."),
    ]

    for user_message, assistant_message in conversations:
        short_memory.add_turn(user_message, assistant_message)

    print(short_memory.get_context())

    print("\n=== LONG-TERM MEMORY TEST ===")

    long_memory = LongTermMemory()

    long_memory.add_memory("The user is learning MCP server development in Python.")
    long_memory.add_memory("The user is working on RAG and hybrid retrieval.")
    long_memory.add_memory("The user is developing an IT helpdesk agent.")

    results = long_memory.search_memory("What is the user learning?")
    print("Retrieved memories:")
    for result in results:
        print("-", result)

    print("\n=== CONTEXT BUDGET TEST ===")

    fits = manage_context(
        system_prompt="You are a helpful IT support assistant.",
        tool_schemas="get_ticket, create_ticket, search_kb",
        retrieved_chunks="Account recovery and password reset policy details.",
        conversation_history=short_memory.get_context(),
    )

    print("Context fits budget:", fits)


if __name__ == "__main__":
    main()
