"""The Planner's language model interface (SPEC-PLN v1 LM-1 to LM-11; DD-PLN-1, DD-PLN-2; PLN-5).

The names are given by the submodules, each with its own `__all__` (CL-PLN-10); this package
module imports none of them:

- `planner.llm.prompts`: the three system prompts and the JSON Schemas (LM-9, LM-10);
- `planner.llm.privacy`: the check before anything is sent (LM-6, CL-PLN-21, CL-PLN-22);
- `planner.llm.budget`: the model, the prices and the spend guard (LM-1, LM-4, CL-PLN-19,
  CL-PLN-20);
- `planner.llm.transport`: `AnthropicTransport`, the only place that may load the Anthropic SDK,
  inside the function that makes the client (LM-3, LM-5);
- `planner.llm.steps`: `LlmPlanner`, the `planner.types.PlannerSteps` over a transport (LM-2,
  LM-8, LM-11).

Importing this package or any of its submodules loads no SDK and no HTTP client (CL-PLN-11). No
module outside `planner/llm/` imports it (DD-PLN-2). Nothing here opens a file, writes a log or
prints; `planner.llm.transport` reads the environment variable `ANTHROPIC_BASE_URL` and no other
(LM-3, DD-PLN-4).

`_no_chain` (private, for the submodules only) is the one error exit of the package's public
functions and methods: the exception they raise leaves with no `__cause__` and no `__context__`,
also when the caller is handling another exception at the time (R1-37-01, DD-CON-2).

Real calls are BLOCKED (W-PLN-LIVE): no API spending for development, the demo or E2 is
authorized, and nothing in the product makes the `SpendAuthorization` a real call needs. The
prompts were not tried with the real API; scripted results are not the model's behaviour.
"""
import functools

__all__: list[str] = []


def _no_chain(function):
    """The decorated function raises its own exception (TypeError or ValueError with a fixed
    message, or any other exception that gets out) as the same object with its chain cleared:
    `__cause__` and `__context__` are None, so a formatted traceback shows nothing of an exception
    the caller was handling. The kind of the exception is not changed."""
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except Exception as error:  # noqa: BLE001 - the same object is raised again, chain cleared
            error.__cause__ = None
            error.__context__ = None
            error.__suppress_context__ = False
            raise error
    return wrapper
