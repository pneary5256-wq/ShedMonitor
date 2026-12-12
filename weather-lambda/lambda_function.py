
"""
ShedMonitor - AWS Lambda Weather Collector

Retrieves current outdoor weather conditions from Open-Meteo,
calculates additional environmental measurements and stores
the results in Amazon DynamoDB.

AWS configuration:
- Runtime: Python 3.14
- Handler: lambda_function.lambda_handler
- Trigger: EventBridge Scheduler (hourly)
- DynamoDB table: ShedMonitorOutdoorWeatherReadings
- Location: Pontefract, UK
"""

import json
import math
import urllib.request
import boto3
from decimal import Decimal


# Connect to DynamoDB using the Lambda execution role.
# No AWS credentials are stored in this source file.
dynamodb = boto3.resource("dynamodb")

table = dynamodb.Table(
    "ShedMonitorOutdoorWeatherReadings"
)


def calculate_environment(temperature, humidity):
    """
    Calculate dew point and absolute humidity.

    Uses the same formulas as ShedMonitor's existing
    environment.py module.

    Dashboard notes:
    - Absolute humidity is retained for indoor/outdoor
      moisture comparisons.
    - Dew point is stored in DynamoDB but is not currently
      presented as a separate dashboard measurement.
      It is retained for potential future analysis.
    """

    if humidity <= 0 or humidity > 100:
        raise ValueError("Invalid humidity value")

    # Calculate dew point in degrees Celsius.
    a = 17.625
    b = 243.04

    alpha = (
        math.log(humidity / 100)
        + (a * temperature) / (b + temperature)
    )

    dew_point = (b * alpha) / (a - alpha)

    # Calculate absolute humidity in g/m³.
    # This allows moisture content to be compared between
    # indoor and outdoor air independently of relative humidity.
    saturation_vapour_pressure = (
        6.112
        * math.exp((17.67 * temperature) / (temperature + 243.5))
    )

    actual_vapour_pressure = (
        saturation_vapour_pressure * humidity / 100
    )

    absolute_humidity = (
        216.7 * actual_vapour_pressure
        / (temperature + 273.15)
    )

    return {
        "dew_point": round(dew_point, 2),
        "absolute_humidity": round(absolute_humidity, 2)
    }


def lambda_handler(event, context):

    # Outdoor weather location: Pontefract, UK.
    # These variables document the location, although the
    # current API URL below contains the coordinates directly.
    latitude = 53.69
    longitude = -1.31

    # Request current weather measurements from Open-Meteo.
    # The API supplies temperature and relative humidity.
    # UTC is used to maintain consistent timestamps across
    # indoor and outdoor readings.
    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=53.69"
        "&longitude=-1.31"
        "&current=temperature_2m,relative_humidity_2m"
        "&timezone=UTC"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "ShedMonitor/1.0"}
    )

    with urllib.request.urlopen(request, timeout=10) as response:
        weather_data = json.loads(response.read().decode("utf-8"))

    # Extract the latest weather measurements.
    current = weather_data["current"]

    temperature = float(current["temperature_2m"])
    humidity = float(current["relative_humidity_2m"])
    timestamp = current["time"] + ":00Z"

    # Derive additional environmental measurements.
    # These are not supplied directly by the weather API.
    calculations = calculate_environment(
        temperature,
        humidity
    )

    # Prepare the DynamoDB record.
    # Decimal is used because DynamoDB does not accept
    # standard Python floating-point values for numeric fields.
    item = {
        "location_id": "Pontefract",
        "timestamp_iso": timestamp,
        "temperature": Decimal(str(round(temperature, 2))),
        "humidity": Decimal(str(round(humidity, 2))),
        "dew_point": Decimal(str(calculations["dew_point"])),
        "absolute_humidity": Decimal(
            str(calculations["absolute_humidity"])
        ),
        "source": "Open-Meteo"
    }

    # Store the outdoor weather reading in DynamoDB.
    # The EventBridge schedule invokes this function hourly.
    table.put_item(Item=item)

    print("Weather reading successfully stored:")
    print(item)

    # Return the collected measurements for execution
    # results and logging. The dashboard retrieves its data
    # separately through the FastAPI application.
    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Weather reading successfully stored",
            "location": "Pontefract",
            "timestamp": timestamp,
            "temperature": temperature,
            "humidity": humidity,
            "dew_point": calculations["dew_point"],
            "absolute_humidity": calculations["absolute_humidity"]
        })
    }
