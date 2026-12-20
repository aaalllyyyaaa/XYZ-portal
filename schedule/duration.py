def shift_minutes(start, end):
    """return the length of a same-day shift, or none for an invalid interval"""
    start_minutes = start.hour * 60 + start.minute
    end_minutes = end.hour * 60 + end.minute

    if end_minutes <= start_minutes:
        return None

    return end_minutes - start_minutes


def format_duration(minutes):
    if minutes is None:
        return "—"

    hours, remainder = divmod(minutes, 60)
    if hours == 0:
        return f"{remainder} min"
    if remainder == 0:
        return f"{hours} h"
    return f"{hours} h {remainder} min"
