
import math


def calculate_environment(temperature, humidity):
    """
    Calculate dew point and absolute humidity.

    temperature: degrees Celsius
    humidity: relative humidity percentage
    """

    # Convert DynamoDB Decimal values into standard Python floats
    temperature = float(temperature)
    humidity = float(humidity)

    # Prevent invalid calculations
    if humidity <= 0 or humidity > 100:
        raise ValueError(
            "Humidity must be greater than 0 and no more than 100"
        )

    # Magnus formula for dew point
    a = 17.625
    b = 243.04

    alpha = (
        math.log(humidity / 100)
        + (a * temperature) / (b + temperature)
    )

    dew_point = (b * alpha) / (a - alpha)

    # Calculate absolute humidity in grams per cubic metre
    saturation_vapour_pressure = (
        6.112
        * math.exp((17.67 * temperature) / (temperature + 243.5))
    )

    actual_vapour_pressure = (
        saturation_vapour_pressure * humidity / 100
    )

    absolute_humidity = (
        216.7 * actual_vapour_pressure / (temperature + 273.15)
    )

    return {
        "dew_point": round(dew_point, 2),
        "absolute_humidity": round(absolute_humidity, 2)
    }
