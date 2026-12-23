"""Design primitives, not a population simulation."""


def lifetime_mean(tau, q_juvenile, q_adult):
    """Expected learning periods before death, learning before annual mortality."""
    if tau < 0 or not 0 <= q_juvenile <= 1 or not 0 <= q_adult < 1:
        raise ValueError('invalid age or annual survival probability')
    return sum(q_juvenile ** a for a in range(tau)) + q_juvenile ** tau / (1 - q_adult)


def calibrated_adult_survival(tau, q_juvenile, target_lifetime):
    """Solve exactly for adult survival in a two-stage geometric schedule."""
    if tau < 0 or not 0 < q_juvenile <= 1 or target_lifetime <= 0:
        raise ValueError('invalid parameters')
    remaining = target_lifetime - sum(q_juvenile ** a for a in range(tau))
    if remaining <= 0:
        raise ValueError('target lifetime is too short for the juvenile schedule')
    adult = 1 - q_juvenile ** tau / remaining
    if not 0 <= adult < 1:
        raise ValueError('invalid adult hazard')
    return adult


def matched_adult_grant(tau, q_juvenile, q_adult, juvenile_grant):
    """Per-adult-year grant matching expected youth grant under universal support.

    The expectation includes deaths before adulthood; unused grants after
    acquisition and endogenous support denial require separate accounting.
    """
    if tau < 0 or not 0 < q_juvenile <= 1 or not 0 <= q_adult < 1 or juvenile_grant < 0:
        raise ValueError('invalid grant or survival')
    juvenile_periods = sum(q_juvenile ** age for age in range(tau))
    expected_adult_periods = q_juvenile ** tau / (1-q_adult)
    return juvenile_grant * juvenile_periods / expected_adult_periods


def provision(juveniles, adults, skilled_adults, regime, slots_per_teacher=3):
    """Exploratory accounting in teaching-slot units, not calories.

    In paid regimes, each supported youth consumes one slot. Capped support
    additionally permits at most one dependent per two adults.
    """
    if min(juveniles, adults, skilled_adults) < 0 or skilled_adults > adults:
        raise ValueError('invalid band counts')
    capacity = slots_per_teacher * skilled_adults
    if regime == 'free':
        return juveniles, 0, capacity
    if regime not in ('moderate', 'capped'):
        raise ValueError('unknown provisioning regime')
    supported = min(juveniles, capacity)
    if regime == 'capped':
        supported = min(supported, adults // 2)
    return supported, supported, capacity - supported

