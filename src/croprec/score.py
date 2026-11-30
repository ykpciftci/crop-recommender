from croprec.crops import Range


def score_range(value: float, r: Range) -> float:
    if r.opt_low <= value <= r.opt_high:
        return 1.0
    if value <= r.min or value > r.max:
        return 0.0
    if r.min < value < r.opt_low:
        return (value - r.min) / (r.opt_low - r.min)
    return (r.max - value) / (r.max - r.opt_high)
