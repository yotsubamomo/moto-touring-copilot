"""Sources: the deterministic data tools of the plan (DESIGN.md §9.1).

What exists here:

- `fuel`: the fuel tool, `compute_fuel_plan` and `FuelComputation` (SPEC-VAL v1 FU-1 to FU-8). It
  only computes: the opening hours come in already normalised, and reading a station snapshot or
  parsing opening-hours text is not built here (G-SRC).

Missing data gives UNKNOWN or null, never a default value (DESIGN.md §9.2): no full tank is
assumed. `sources/fuel.py` imports only the standard library, `moto_copilot.plan` and
`moto_copilot.contracts.validate.checkpoint_arrival` (DD-VAL-2). The validator does not import this
package; rule 2 (`validator.judge_rule2`) reads the `FuelComputation` it is given.
"""
from .fuel import FuelComputation, compute_fuel_plan

__all__ = ["FuelComputation", "compute_fuel_plan"]
