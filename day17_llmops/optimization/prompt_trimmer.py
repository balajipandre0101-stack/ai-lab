"""Day 17 - Activity 2: Prompt trimming utility."""

import re


def trim_prompt(prompt: str, max_words: int = 120) -> tuple[str, int, int]:
    """Remove extra whitespace and limit prompt length."""

    # Normalize repeated spaces and blank lines.
    cleaned = re.sub(r"\s+", " ", prompt).strip()

    original_words = len(cleaned.split())

    # Keep only the first max_words.
    trimmed = " ".join(cleaned.split()[:max_words])

    trimmed_words = len(trimmed.split())

    return trimmed, original_words, trimmed_words


if __name__ == "__main__":
    sample_prompt = """
    You are an IT helpdesk assistant.

    Please provide a clear and accurate answer.

    The user needs help with an account lockout.
    Explain the steps to verify the account, check the lockout policy,
    confirm the identity of the user, and guide them through the
    approved password reset process.

    Avoid making assumptions. Follow company security policies.
    """

    result, original, final = trim_prompt(
        sample_prompt,
        max_words=25,
    )

    print("DAY 17 - PROMPT TRIMMING TEST")
    print("=" * 50)
    print("Original word count:", original)
    print("Trimmed word count:", final)
    print("Words removed:", original - final)
    print("\nTrimmed prompt:")
    print(result)

    print("\nPrompt trimming test completed.")
