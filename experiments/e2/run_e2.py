"""E2 Runner command line (SPEC-E2 v2 RN-1 to RN-8; E2-7; SPEC-WX v1 WX-5 scope (3); H-1 to H-4).

    PYTHONPATH=src python experiments/e2/run_e2.py verify <frozen set>
    PYTHONPATH=src python experiments/e2/run_e2.py run --set formal|pilot <frozen set> \
        --out-dir <existing empty folder outside experiments/e2/freeze/> \
        --cap-usd <authorized amount> --authorization-ref docs/governance/records/<record>
    PYTHONPATH=src python experiments/e2/run_e2.py oracle <frozen set without --research-dir> \
        --run-dir <the run's folder> --run-sha256 <printed by run> --out <judgements file>
    PYTHONPATH=src python experiments/e2/run_e2.py report <frozen set without --research-dir> \
        --run-dir <the run's folder> --run-sha256 <printed by run> \
        --judgements <file> --judgements-sha256 <printed by oracle> --json-out <file> --markdown-out <file>

    <frozen set> = --manifest <dir>/E2FM-<YYYYMMDD>-<NN>.json --manifest-sha256 <rule T> \
        --tracked-dir <bank files> --data-dir <data bundles and route catalogs> \
        --snapshot-dir <route snapshot store> --research-dir <the E1 freeze's two research tables>

The SPEC is `docs/governance/records/decisions/derivation-spec-e2.md` (section 5.7, the Ticket in
section 6.7, section 14). The steps are `runner.py`'s: `verify`, `run`, `score` (here `oracle`)
and `make_report` (here `report`); see its module text for what each checks and writes.

RN-7 (H-1): a `SpendAuthorization` is made here and only here, and only from `--cap-usd` and
`--authorization-ref` given together on the command line; `--authorization-ref` must name a file
that exists below `docs/governance/records/` of this repository. Nothing is read from an
environment variable or a settings file to make it, and without both options no transport is
made and `run` is refused. The three transports (`transport.a1_transport`, `a2_transport` and the
product `AnthropicTransport` under A3's TI wrapper) are made with that one object, so they share its
one ledger (GR-4, CL-PLN-20); `--cap-usd` is that ledger's cap (CL-E2-18: the work item's
sub-amount rule is the executing session's). Running `run` is the acceptor's decision (RB-4, OC-1
section 4.2): W-E2-PILOT and W-E2-RUN are BLOCKED. A3's rule 3 provider is the product's
(`RULE3_PROVIDER` = `runner.product_rule3_input`, TI-E2-R3: `planner.rule3_provider.build_rule3_input`
on each question's frozen `weather`); `run` refuses a manifest whose frozen data has no usable
`weather` (RN-6, WX-5 scope (3); `runner.check_weather`), before any transport is called.

Standard output: counts and SHA-256 only (RN-1). A refusal or a stop is printed on standard error
by its rule, never with a value; the budget reminder (80% of the cap, AP2-8) is printed there too.
This program reads no `.env`, prints no key and sends nothing by itself; any output of it on
synthetic data is not an E2 result.
"""
from __future__ import annotations

import argparse
import datetime as dt
import math
import os
import re
import sys
from pathlib import Path

import runner  # experiments/e2/runner.py (E2-7)
import transport as e2_transport  # experiments/e2/transport.py (E2-6)
from moto_copilot.planner.llm.budget import SpendAuthorization, ledger_for

REPO_ROOT = runner.REPO_ROOT
AUTHORIZATION_DIRECTORY = "docs/governance/records"
"""RN-7: `--authorization-ref` names a file below this folder of the repository."""
RULE3_PROVIDER = runner.product_rule3_input
"""RN-6, TI-E2-R3 (WX-5 scope (3)): the product's rule 3 provider for A3, built from each question's
frozen `weather` (`planner.rule3_provider.build_rule3_input`)."""
PROG = "run_e2.py"  # fixed: argparse would otherwise derive it from sys.argv[0], which may hold a path
_ARGUMENT_ERROR = re.compile(r"argument ([^:]+): .*", re.DOTALL)
_REQUIRED_ERROR = "the following arguments are required: "


def _now() -> dt.datetime:
    return dt.datetime.now(runner.TAIPEI)


class _SafeArgumentParser(argparse.ArgumentParser):
    """An argparse parser whose errors never echo what was typed (the freeze scripts' rule)."""

    def error(self, message: str):
        self.exit(2, f"refused (invalid_arguments): {_safe_argument_error(self, message)}\n")


def _safe_argument_error(parser: argparse.ArgumentParser, message: str) -> str:
    known = {option for action in parser._actions for option in action.option_strings}
    known |= {action.dest for action in parser._actions}
    match = _ARGUMENT_ERROR.fullmatch(message)
    if match and all(name in known for name in match.group(1).split("/")):
        return f"argument {match.group(1)}: missing, invalid or conflicting value (value not shown)"
    if message.startswith(_REQUIRED_ERROR):
        names = message[len(_REQUIRED_ERROR):].split(", ")
        if all(name in known for name in names):
            return f"{_REQUIRED_ERROR}{', '.join(names)}"
    return "unrecognized or extra arguments (not shown); see --help"


def _frozen_set(sub: argparse.ArgumentParser, *, research: bool) -> None:
    sub.add_argument("--manifest", type=Path, required=True, help="<dir>/E2FM-<YYYYMMDD>-<NN>.json")
    sub.add_argument("--manifest-sha256", required=True, help="the E2 manifest's rule-T SHA-256")
    sub.add_argument("--tracked-dir", type=Path, required=True, help="folder of the bank, key, Profile, vocabulary")
    sub.add_argument("--data-dir", type=Path, required=True, help="folder of the data bundles and route catalogs")
    sub.add_argument("--snapshot-dir", type=Path, required=True, help="the route snapshot store")
    if research:
        sub.add_argument("--research-dir", type=Path, required=True,
                         help="folder of the E1 freeze's research pace table and derived segment table (RB-7)")


def _parser() -> argparse.ArgumentParser:
    parser = _SafeArgumentParser(prog=PROG, allow_abbrev=False,
                                 description="E2 Runner (SPEC-E2 E2-7). Prints counts and SHA-256 only.")
    commands = parser.add_subparsers(dest="command", required=True)
    sub = commands.add_parser("verify", allow_abbrev=False)
    _frozen_set(sub, research=True)
    sub = commands.add_parser("run", allow_abbrev=False)
    sub.add_argument("--set", dest="set_name", required=True, choices=runner.SETS)
    _frozen_set(sub, research=True)
    sub.add_argument("--out-dir", type=Path, required=True, help="existing empty folder for the retained run")
    sub.add_argument("--cap-usd", help="the authorized amount in US$ (RN-7)")
    sub.add_argument("--authorization-ref", help="the record of the authorization, below docs/governance/records/")
    sub = commands.add_parser("oracle", allow_abbrev=False)
    _frozen_set(sub, research=False)
    sub.add_argument("--run-dir", type=Path, required=True)
    sub.add_argument("--run-sha256", required=True, help="printed by run")
    sub.add_argument("--out", type=Path, required=True, help="the judgements file, created once")
    sub = commands.add_parser("report", allow_abbrev=False)
    _frozen_set(sub, research=False)
    sub.add_argument("--run-dir", type=Path, required=True)
    sub.add_argument("--run-sha256", required=True, help="printed by run")
    sub.add_argument("--judgements", type=Path, required=True)
    sub.add_argument("--judgements-sha256", required=True, help="printed by oracle")
    sub.add_argument("--json-out", type=Path, required=True)
    sub.add_argument("--markdown-out", type=Path, required=True)
    return parser


# ================================================================ RN-7

def _inside(path: Path, directory: Path) -> bool:
    child = os.path.normcase(str(path.resolve()))
    parent = os.path.normcase(str(directory.resolve()))
    try:
        return os.path.commonpath([child, parent]) == parent and child != parent
    except ValueError:  # different drives
        return False


def authorization(cap_usd, reference) -> SpendAuthorization:
    """RN-7: the one `SpendAuthorization` of a run, from the two command-line values only. The
    reference must be a file below `docs/governance/records/` of the repository (as given, relative
    to the repository root, or absolute). Raises runner.RunnerRefused; nothing is made then."""
    if cap_usd is None or reference is None:
        raise runner.RunnerRefused("no_authorization", "run needs --cap-usd and --authorization-ref together; "
                                   "no transport is made without them (RN-7)")
    try:
        cap = float(cap_usd)
    except (TypeError, ValueError):
        raise runner.RunnerRefused("no_authorization", "--cap-usd is not a number") from None
    if not (math.isfinite(cap) and cap > 0):
        raise runner.RunnerRefused("no_authorization", "--cap-usd is not a finite amount greater than 0")
    path = Path(reference)
    if not path.is_absolute():
        path = Path(REPO_ROOT) / path
    records = Path(REPO_ROOT).joinpath(*AUTHORIZATION_DIRECTORY.split("/"))
    if not (_inside(path, records) and path.is_file()):
        raise runner.RunnerRefused("no_authorization", "--authorization-ref is not an existing file below "
                                   "docs/governance/records/ (RN-7)")
    return SpendAuthorization(cap, path.resolve().relative_to(Path(REPO_ROOT).resolve()).as_posix())


def make_transports(spend: SpendAuthorization) -> runner.Transports:
    """GR-4, RN-7: the three transports of one authorization object (one ledger)."""
    return runner.Transports(e2_transport.a1_transport(spend), e2_transport.a2_transport(spend),
                             e2_transport.AnthropicTransport(spend))


# ================================================================ main

def _frozen_args(args) -> dict:
    return {"manifest_path": args.manifest, "manifest_sha256": args.manifest_sha256, "tracked_dir": args.tracked_dir,
            "data_dir": args.data_dir, "snapshot_dir": args.snapshot_dir}


def _verify(args) -> None:
    v = runner.verify(**_frozen_args(args), research_dir=args.research_dir, repo_root=REPO_ROOT)
    print(f"questions: {len(v.frozen.questions)}")
    print(f"route snapshots: {len(v.manifest['route_snapshots'])}")
    print(f"route catalogs: {len(v.manifest['route_catalogs'])}")
    print(f"data bundles: {len(v.manifest['data_bundles'])}")
    print(f"code files: {len(v.manifest['code']['files'])}")
    print(f"E2 freeze manifest sha256: {v.manifest_sha256}")
    print(f"E1 freeze manifest sha256: {v.manifest['e1_manifest']['sha256']}")


def _run(args) -> None:
    spend = authorization(args.cap_usd, args.authorization_ref)   # before anything else is read (RN-7)
    result = runner.run(set_name=args.set_name, **_frozen_args(args), research_dir=args.research_dir,
                        out_dir=args.out_dir, transports=make_transports(spend), rule3_provider=RULE3_PROVIDER,
                        now=_now(), ledger=ledger_for(spend), cap_usd=spend.cap_usd, repo_root=REPO_ROOT)
    if result.budget_reminder is not None:
        print("budget reminder: the estimate reached 80% of --cap-usd (AP2-8)", file=sys.stderr)
    if result.stop is not None:
        print(f"stopped ({result.stop['detail']}): the question was not completed; nothing is retried (RN-6)",
              file=sys.stderr)
    print(f"questions planned: {result.n_planned}")
    print(f"questions completed: {result.n_completed}")
    print(f"answers retained: {result.n_records}")
    print(f"run record sha256: {result.run_sha256}")


def _oracle(args) -> None:
    result = runner.score(**_frozen_args(args), run_dir=args.run_dir, run_sha256=args.run_sha256,
                          out_path=args.out, repo_root=REPO_ROOT)
    print(f"answers judged: {result.n_answers}")
    print(f"judgements sha256: {result.judgements_sha256}")


def _report(args) -> None:
    result = runner.make_report(**_frozen_args(args), run_dir=args.run_dir, run_sha256=args.run_sha256,
                                judgements_path=args.judgements, judgements_sha256=args.judgements_sha256,
                                json_out=args.json_out, markdown_out=args.markdown_out, repo_root=REPO_ROOT)
    print(f"questions completed: {result.n_completed}")
    print(f"report json sha256: {result.json_sha256}")
    print(f"report markdown sha256: {result.markdown_sha256}")


_COMMANDS = {"verify": _verify, "run": _run, "oracle": _oracle, "report": _report}


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        _COMMANDS[args.command](args)
    except runner.RunnerRefused as error:  # messages carry no value, path, id or text
        print(str(error), file=sys.stderr)
        return 2
    except Exception as error:  # anything else: the type only, its message may hold a path
        print(f"failed ({type(error).__name__})", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
