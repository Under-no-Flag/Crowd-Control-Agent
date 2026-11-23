"""Compare published camera measurements at the decision clock, with explicit units and masks."""
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class CameraCell:
    camera: str
    first_s: int
    last_s: int
    metric: str
    unit: str
    available_at_s: float
    valid: bool
    value: float | None

    @property
    def key(self):
        return (self.camera, self.first_s, self.last_s, self.metric)


def indexed(cells, issue_s):
    if not math.isfinite(issue_s):
        raise ValueError("A finite decision time is required")
    result = {}
    for cell in cells:
        if (not cell.camera or not cell.metric or not cell.unit or cell.first_s > cell.last_s or
                not all(math.isfinite(x) for x in (cell.first_s, cell.last_s, cell.available_at_s)) or
                cell.available_at_s < cell.last_s):
            raise ValueError("Invalid camera, measurement unit, observation window or release time")
        if cell.available_at_s > issue_s:
            continue
        if type(cell.valid) is not bool or (cell.valid and (cell.value is None or not math.isfinite(cell.value))):
            raise ValueError("A valid observation needs a finite measured value")
        if not cell.valid and cell.value is not None:
            raise ValueError("Masked observations must carry no numerical value")
        if cell.key in result:
            raise ValueError(f"Duplicate camera measurement: {cell.key}")
        result[cell.key] = cell
    return result


def match_cameras(template, observations, *, issue_s, widths, threshold=1.0):
    """Strict matching of availability masks. Each width shares the physical unit of its cell.

    Both inputs use the same decision-relative or absolute clock. A zero width
    requests an exact comparison. Camera views are never summed across overlap.
    """
    if not math.isfinite(threshold) or threshold < 0:
        raise ValueError("The matching threshold must be finite and nonnegative")
    work = indexed(template, issue_s)
    observed = indexed(observations, issue_s)
    comparisons = []
    mismatch = unavailable = 0
    for key in sorted(work.keys() | observed.keys()):
        model, measured = work.get(key), observed.get(key)
        if model and measured and model.unit != measured.unit:
            raise ValueError(f"Unit mismatch for {key}")
        has_model = bool(model and model.valid)
        has_measure = bool(measured and measured.valid)
        if has_model != has_measure:
            mismatch += 1
        elif not has_model:
            unavailable += 1
        else:
            width = widths[key]
            if not math.isfinite(width) or width < 0:
                raise ValueError(f"Invalid error width for {key}")
            delta = abs(model.value - measured.value)
            fits = (delta == 0 if width == 0 else delta/width <= threshold)
            comparisons.append(dict(camera=model.camera, window_s=[model.first_s,model.last_s],
                                    metric=model.metric, unit=model.unit, abs_difference=delta,
                                    width=width, within= fits))
    accept = bool(comparisons) and mismatch == 0 and all(r["within"] for r in comparisons)
    return dict(accepted=accept, common=len(comparisons), unmatched_masks=mismatch,
                both_unavailable=unavailable, comparisons=comparisons)
