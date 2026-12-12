
from datetime import datetime


def analyse_humidity_duration(
    readings,
    thresholds=(60, 70),
    max_gap_minutes=2
):
    """
    Analyse how long relative humidity remains above
    specified thresholds.

    Duration is estimated using consecutive readings.
    Gaps larger than max_gap_minutes are not counted.

    readings: list of sensor readings
    thresholds: humidity percentages to analyse
    max_gap_minutes: maximum gap between readings
    """

    # Sort readings from oldest to newest
    sorted_readings = sorted(
        readings,
        key=lambda reading: reading["timestamp_iso"]
    )

    # Convert timestamps into datetime objects
    processed_readings = []

    for reading in sorted_readings:

        timestamp = datetime.fromisoformat(
            reading["timestamp_iso"].replace("Z", "+00:00")
        )

        processed_readings.append({
            "timestamp": timestamp,
            "humidity": float(reading["humidity"])
        })

    results = {}

    for threshold in thresholds:

        total_minutes = 0
        longest_minutes = 0
        current_period_minutes = 0
        periods_count = 0

        for index in range(1, len(processed_readings)):

            previous = processed_readings[index - 1]
            current = processed_readings[index]

            gap_minutes = (
                current["timestamp"] - previous["timestamp"]
            ).total_seconds() / 60

            previous_above = previous["humidity"] > threshold
            current_above = current["humidity"] > threshold

            # Only count intervals where both readings are
            # above the threshold and the data gap is acceptable
            if (
                previous_above
                and current_above
                and 0 < gap_minutes <= max_gap_minutes
            ):

                total_minutes += gap_minutes
                current_period_minutes += gap_minutes

                longest_minutes = max(
                    longest_minutes,
                    current_period_minutes
                )

            else:

                if current_period_minutes > 0:
                    periods_count += 1

                current_period_minutes = 0

        # Count the final continuous period
        if current_period_minutes > 0:
            periods_count += 1

        results[str(threshold)] = {
            "threshold_percent": threshold,
            "estimated_total_minutes": round(total_minutes, 2),
            "estimated_longest_period_minutes": round(
                longest_minutes, 2
            ),
            "continuous_periods": periods_count
        }

    return results
