"""Day 17 - Activity 2: Monthly LLM cost estimation."""

QUERIES_PER_DAY = 1000
DAYS_PER_MONTH = 30

# Illustrative average token assumptions per query.
INPUT_TOKENS = 500
OUTPUT_TOKENS = 200

# Local Ollama inference has no per-token API charge.
LOCAL_INPUT_COST_PER_MILLION = 0.0
LOCAL_OUTPUT_COST_PER_MILLION = 0.0


def estimate_monthly_cost(
    queries_per_day: int,
    input_tokens: int,
    output_tokens: int,
    input_cost_per_million: float,
    output_cost_per_million: float,
) -> dict:
    monthly_queries = queries_per_day * DAYS_PER_MONTH

    total_input_tokens = monthly_queries * input_tokens
    total_output_tokens = monthly_queries * output_tokens

    input_cost = (total_input_tokens / 1_000_000) * input_cost_per_million

    output_cost = (total_output_tokens / 1_000_000) * output_cost_per_million

    return {
        "monthly_queries": monthly_queries,
        "input_tokens": total_input_tokens,
        "output_tokens": total_output_tokens,
        "input_cost": input_cost,
        "output_cost": output_cost,
        "total_cost": input_cost + output_cost,
    }


if __name__ == "__main__":
    result = estimate_monthly_cost(
        QUERIES_PER_DAY,
        INPUT_TOKENS,
        OUTPUT_TOKENS,
        LOCAL_INPUT_COST_PER_MILLION,
        LOCAL_OUTPUT_COST_PER_MILLION,
    )

    print("DAY 17 - MONTHLY LLM COST ESTIMATION")
    print("=" * 50)
    print("Queries per day:", QUERIES_PER_DAY)
    print("Days per month:", DAYS_PER_MONTH)
    print("Monthly queries:", result["monthly_queries"])
    print("Total input tokens:", result["input_tokens"])
    print("Total output tokens:", result["output_tokens"])
    print("Input cost: $", result["input_cost"])
    print("Output cost: $", result["output_cost"])
    print("Estimated monthly API cost: $", result["total_cost"])
    print("\nNote: Local Ollama inference has no per-token API charge.")
    print("Hardware, electricity, and maintenance costs are not included.")
