"""The Planner's language model interface (SPEC-PLN v1 LM-1 to LM-11; DD-PLN-1, DD-PLN-2; PLN-5).

The names are given by the submodules, each with its own `__all__` (CL-PLN-10); this package
module imports none of them:

- `planner.llm.prompts`: the three system prompts and the JSON Schemas (LM-9, LM-10);
- `planner.llm.privacy`: the check before anything is sent (LM-6);
- `planner.llm.budget`: the model, the prices and the spend guard (LM-1, LM-4);
- `planner.llm.transport`: `AnthropicTransport`, the only place that may load the Anthropic SDK,
  inside the function that makes the client (LM-3, LM-5);
- `planner.llm.steps`: `LlmPlanner`, the `planner.types.PlannerSteps` over a transport (LM-2,
  LM-8, LM-11).

Importing this package or any of its submodules loads no SDK and no HTTP client (CL-PLN-11). No
module outside `planner/llm/` imports it (DD-PLN-2). Nothing here opens a file, writes a log or
prints; `planner.llm.transport` reads the environment variable `ANTHROPIC_BASE_URL` and no other
(LM-3, DD-PLN-4).

Real calls are BLOCKED (W-PLN-LIVE): no API spending for development, the demo or E2 is
authorized, and nothing in the product makes the `SpendAuthorization` a real call needs. The
prompts were not tried with the real API; scripted results are not the model's behaviour.
"""

__all__: list[str] = []
