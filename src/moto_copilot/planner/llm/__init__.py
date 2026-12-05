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

The error boundary (private, for the submodules only; R1-37-01, R2 6.1 of #37, DD-CON-2):

- `_fixed(kind, message)` makes one of this package's own errors: a TypeError or ValueError with a
  fixed message that names a function or a field and never a value;
- `_no_chain(function)` wraps a public function or method. An error made by `_fixed` leaves as the
  same object; any other `Exception` (an argument-binding error, which Python words with the names
  of unknown keyword arguments, an error raised by a caller-supplied object, an AttributeError) is
  replaced by a new error of the same builtin kind (TypeError, ValueError, AttributeError,
  LookupError, ArithmeticError, otherwise RuntimeError) with a fixed message that names only the
  function. Either way it leaves with no `__cause__` and no `__context__`, also when the caller is
  handling another exception at the time, so neither its text nor a formatted traceback shows
  anything of the caller's exception or of the input;
- `_guarded(cls)` applies `_no_chain` to every public or dunder function of a class, including
  the methods `dataclasses` generates (`__init__`, `__setattr__`, `__eq__`, ...), so a wrong call
  of a constructor is covered too.

Real calls are BLOCKED (W-PLN-LIVE): no API spending for development, the demo or E2 is
authorized, and nothing in the product makes the `SpendAuthorization` a real call needs. The
prompts were not tried with the real API; scripted results are not the model's behaviour.
"""
import functools
import types

__all__: list[str] = []

_MARK = object()          # only `_fixed` puts it on an error
_BOUNDARY = "_planner_llm_boundary"
_KINDS = (TypeError, ValueError, AttributeError, LookupError, ArithmeticError)


def _fixed(kind, message: str):
    """One of this package's own errors: `kind(message)` with a fixed message, marked as such."""
    error = kind(message)
    error._planner_llm_fixed = _MARK
    return error


def _is_fixed(error) -> bool:
    marked = False
    try:
        marked = object.__getattribute__(error, "__dict__").get("_planner_llm_fixed") is _MARK
    except Exception:  # noqa: BLE001 - an error that cannot be looked at is not one of ours
        marked = False
    return marked


def _replacement(error, function):
    kind = next((k for k in _KINDS if isinstance(error, k)), RuntimeError)
    name = getattr(function, "__qualname__", None)
    name = name if type(name) is str else "a planner.llm function"
    return _fixed(kind, f"{name} failed ({kind.__name__}); the details are not shown")


def _raise_without_chain(error):
    try:
        raise error
    except BaseException as same:  # noqa: BLE001 - the same object, raised again with no chain
        same.__cause__ = None
        same.__context__ = None
        same.__suppress_context__ = False
        raise same


def _no_chain(function):
    """The error boundary of one public function or method (see the module text)."""
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except Exception as error:  # noqa: BLE001 - replaced or raised again, chain cleared
            _raise_without_chain(error if _is_fixed(error) else _replacement(error, function))
    setattr(wrapper, _BOUNDARY, True)
    return wrapper


def _guarded(cls):
    """`_no_chain` on every public or dunder function of `cls` (generated ones included)."""
    for name, value in list(cls.__dict__.items()):
        dunder = name.startswith("__") and name.endswith("__")
        if name.startswith("_") and not dunder:
            continue
        if isinstance(value, types.FunctionType) and not getattr(value, _BOUNDARY, False):
            setattr(cls, name, _no_chain(value))
    return cls
