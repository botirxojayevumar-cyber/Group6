"""Cold-chain alarm rules (group 6).

Events are created when a condition STARTS, so the history is not flooded
with one row per second:
  temperature_excursion  |cargo - target| > TEMP_TOLERANCE begins
  excursion_end          the temperature is back inside the tolerance
  excessive_shock        shock_g > SHOCK_LIMIT (every such reading: shocks are short)
  door_open              the door changes from closed to open
  refrigeration_off      the refrigeration unit changes from on to off
"""


def is_excursion(reading, settings):
    return abs(reading.temperature_c - reading.setpoint_c) > settings.tolerance


def evaluate(reading, previous, settings):
    """Return event types and observed excursion seconds for this interval."""
    events = []
    excursion = is_excursion(reading, settings)
    was_outside = previous is not None and is_excursion(previous, settings)

    if excursion and not was_outside:
        events.append("temperature_excursion")
    if not excursion and was_outside:
        events.append("excursion_end")
    if reading.shock_g > settings.shock_limit:
        events.append("excessive_shock")
    if reading.door_open and not (previous is not None and previous.door_open):
        events.append("door_open")
    if not reading.refrigeration_active and (previous is None or previous.refrigeration_active):
        events.append("refrigeration_off")

    seconds = 0.0
    if excursion and was_outside and previous.run_id == reading.run_id:
        delta = (reading.timestamp - previous.timestamp).total_seconds()
        if 0 < delta <= settings.max_gap:
            seconds = delta
    return events, seconds
