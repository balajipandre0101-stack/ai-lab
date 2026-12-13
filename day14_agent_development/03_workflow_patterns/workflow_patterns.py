"""Day 14 - Activity 3: Agent workflow patterns."""

import asyncio


# 1. Prompt chaining
def prompt_chaining(request: str) -> str:
    """Pass the output of one step into the next step."""

    print("\n--- Prompt Chaining ---")

    # Step 1: Understand the request
    summary = f"Request summary: {request}"

    # Step 2: Prepare an action using the summary
    action = f"Recommended action based on: {summary}"

    print("Step 1:", summary)
    print("Step 2:", action)

    return action


# 2. Routing
def route_request(request: str) -> str:
    """Route a request to the appropriate handler."""

    request_lower = request.lower()

    if any(word in request_lower for word in ["payment", "invoice", "refund", "bill"]):
        return "billing"

    if any(
        word in request_lower for word in ["laptop", "network", "password", "error"]
    ):
        return "technical"

    return "other"


def handle_billing(request: str) -> str:
    return f"Billing team handles: {request}"


def handle_technical(request: str) -> str:
    return f"Technical team handles: {request}"


def handle_other(request: str) -> str:
    return f"General support handles: {request}"


def routing(request: str) -> str:
    """Select one handler based on the request category."""

    print("\n--- Routing ---")

    category = route_request(request)

    handlers = {
        "billing": handle_billing,
        "technical": handle_technical,
        "other": handle_other,
    }

    print("Selected route:", category)

    return handlers[category](request)


# 3. Parallelization
async def handler(name: str, request: str) -> str:
    """Simulate an independent asynchronous handler."""

    print(f"{name} started")
    await asyncio.sleep(1)
    result = f"{name} completed: {request}"
    print(result)

    return result


async def parallelization(request: str) -> list[str]:
    """Run independent handlers concurrently."""

    print("\n--- Parallelization ---")

    results = await asyncio.gather(
        handler("Billing analysis", request),
        handler("Technical analysis", request),
    )

    return results


# 4. Run all three patterns
async def main() -> None:
    request = "My laptop has a network error."

    prompt_chaining(request)

    print("\nRouting result:")
    print(routing("I need a refund for my invoice."))

    print("\nParallel results:")
    results = await parallelization(request)

    for result in results:
        print(result)
        print(routing("My laptop is not starting."))
        print(routing("I need general information about office timings."))


if __name__ == "__main__":
    asyncio.run(main())
