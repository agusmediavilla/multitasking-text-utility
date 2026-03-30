# Project Report – Multitasking Text Utility

## 1. Architecture Overview

This project implements a minimal AI-powered utility for customer support workflows.  
The system receives a user question from the command line, sends it to the OpenAI API, and returns a structured JSON response that downstream systems can consume reliably.

The architecture is intentionally simple:

- `src/run_query.py` is the executable entry point.
- `src/core.py` handles prompt loading, API invocation, parsing, validation, and metrics logging.
- `src/schema.py` defines and validates the expected JSON contract.
- `src/metrics.py` calculates and stores usage metrics.
- `src/safety.py` implements a lightweight adversarial fallback.
- `prompts/main_prompt.md` contains the system instructions and few-shot examples.

This design keeps the repository small, readable, and reproducible.

## 2. Prompt Engineering Technique

The selected prompt engineering technique is **few-shot prompting**.

This technique was chosen because the project requires stable structured outputs rather than open-ended creative responses. By providing examples of valid JSON responses for common customer-support scenarios, the model is more likely to follow both the expected structure and the desired answer style.

Few-shot prompting was selected because:
- it is easy to implement,
- it is easy to explain,
- it improves consistency for structured outputs,
- it fits the scope of a minimal deliverable.

The prompt also includes explicit schema instructions and response rules.

## 3. Output Contract

The assistant always returns a JSON object with the following fields:

- `answer`: concise support response
- `confidence`: numeric estimate between 0 and 1
- `actions`: recommended next steps
- `category`: one of `general`, `billing`, `technical`, `account`, or `unknown`

This structured response is useful because downstream systems can display, parse, or route outputs without additional post-processing.

## 4. Metrics and Monitoring

Each execution logs the following metrics:

- prompt tokens
- completion tokens
- total tokens
- latency in milliseconds
- estimated cost in USD

These values are appended to `metrics/metrics.csv`.

Sample recorded metrics from this project:

- `tokens_prompt`: 245
- `tokens_completion`: 62
- `total_tokens`: 307
- `latency_ms`: 3706
- `estimated_cost_usd`: 0.000197

A second execution also produced:

- `tokens_prompt`: 243
- `tokens_completion`: 72
- `total_tokens`: 315
- `latency_ms`: 3255
- `estimated_cost_usd`: 0.000212

These metrics provide visibility into model usage, cost, and runtime performance.

## 5. Testing

At least one automated test was required, and this project includes schema validation tests.

The test suite checks:
- a valid JSON response structure,
- an invalid response missing required fields,
- the validity of the safety fallback response.

This is sufficient for a small project because the main implementation risk is schema stability.

## 6. Safety Bonus

As a bonus, a lightweight safety layer was added.

The system checks the incoming question for basic adversarial or prompt-injection patterns, such as attempts to reveal hidden prompts or override instructions. If detected, the request is not sent to the model. Instead, the application returns a fallback JSON response with low confidence and a safe recommendation.

This approach is intentionally simple and not equivalent to full moderation, but it demonstrates awareness of safety and prompt robustness.

## 7. Challenges and Trade-offs

The main implementation challenge was ensuring valid JSON output consistently. This was addressed through:
- explicit schema instructions,
- few-shot examples,
- JSON output mode,
- local schema validation.

Another trade-off is cost estimation. The project uses static pricing assumptions for the selected model, which makes the system easy to understand and reproduce, but requires manual updates if model pricing changes.

The repository deliberately avoids additional frameworks such as LangChain or FastAPI in order to keep the deliverable minimal and transparent.

## 8. Possible Improvements

Future iterations could add:
- stricter schema validation using Pydantic,
- moderation endpoints,
- a FastAPI endpoint instead of a CLI interface,
- structured logging in JSON,
- retry logic and exception tracing,
- more robust category routing.

## 9. Conclusion

This project meets the main goals of the assignment:
- executable application,
- valid JSON output,
- prompt engineering technique,
- metrics logging,
- automated testing,
- optional safety handling.

It also provides a practical foundation for future extensions such as routing or RAG-based support systems.