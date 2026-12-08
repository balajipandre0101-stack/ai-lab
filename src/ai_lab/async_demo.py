import asyncio
import random
import time


async def fake_llm_call(call_id, delay):
    print(f"LLM Call {call_id} started")

    await asyncio.sleep(delay)

    print(f"LLM Call {call_id} completed")

    return f"Response from LLM Call {call_id}"


async def main():

    # Generate the same delays for both comparisons
    delays = [random.randint(1, 3) for _ in range(5)]

    print("Simulated delays:", delays)

    # Sequential execution
    print("\n--- Sequential Execution ---")

    start = time.perf_counter()

    sequential_results = []

    for i, delay in enumerate(delays, start=1):
        result = await fake_llm_call(i, delay)
        sequential_results.append(result)

    sequential_time = time.perf_counter() - start

    print("Sequential results:", sequential_results)
    print(f"Sequential time: {sequential_time:.2f} seconds")

    # Concurrent execution
    print("\n--- Concurrent Execution ---")

    start = time.perf_counter()

    concurrent_results = await asyncio.gather(
        *[fake_llm_call(i, delay) for i, delay in enumerate(delays, start=1)]
    )

    concurrent_time = time.perf_counter() - start

    print("Concurrent results:", concurrent_results)
    print(f"Concurrent time: {concurrent_time:.2f} seconds")

    # Compare execution times
    print("\n--- Performance Comparison ---")

    print(f"Sequential: {sequential_time:.2f} seconds")
    print(f"Concurrent: {concurrent_time:.2f} seconds")

    print(f"Time saved: {sequential_time - concurrent_time:.2f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
