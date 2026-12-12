
import boto3
from datetime import datetime, timedelta, timezone

from environment import calculate_environment
from fastapi import FastAPI, HTTPException, Query
from boto3.dynamodb.conditions import Key
from fastapi.staticfiles import StaticFiles
from risk_analysis import analyse_humidity_duration


# Initialise FastAPI
app = FastAPI(
    title="ShedMonitor API",
    description="API for retrieving indoor and outdoor environmental data",
    version="1.1.0"
)


# Connect to AWS DynamoDB
dynamodb = boto3.resource(
    "dynamodb",
    region_name="eu-north-1"
)

# Indoor sensor readings
table = dynamodb.Table("ShedMonitorReadings")

# Outdoor weather readings
outdoor_table = dynamodb.Table(
    "ShedMonitorOutdoorWeatherReadings"
)


@app.get("/")
def home():
    return {
        "application": "ShedMonitor",
        "status": "running",
        "message": "ShedMonitor API is operational"
    }


@app.get("/readings")
def get_readings(
    limit: int = Query(default=20, ge=1, le=100),
    hours: int | None = Query(default=None, ge=1, le=168)
):
    try:

        if hours is not None:

            cutoff_time = (
                datetime.now(timezone.utc)
                - timedelta(hours=hours)
            )

            cutoff_iso = cutoff_time.strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            )

            readings = []
            last_key = None

            while True:

                query_parameters = {
                    "KeyConditionExpression": (
                        Key("device_id").eq("ShedMonitor")
                        & Key("timestamp_iso").gte(cutoff_iso)
                    ),
                    "ScanIndexForward": False
                }

                if last_key:
                    query_parameters["ExclusiveStartKey"] = last_key

                response = table.query(**query_parameters)

                readings.extend(response.get("Items", []))

                last_key = response.get("LastEvaluatedKey")

                if not last_key:
                    break

        else:

            response = table.query(
                KeyConditionExpression=Key("device_id").eq("ShedMonitor"),
                ScanIndexForward=False,
                Limit=limit
            )

            readings = response.get("Items", [])

        # Calculate additional indoor environmental measurements
        for reading in readings:

            environmental_data = calculate_environment(
                reading["temperature"],
                reading["humidity"]
            )

            reading.update(environmental_data)

        result = {
            "device_id": "ShedMonitor",
            "count": len(readings),
            "readings": readings
        }

        if hours is not None:
            result["period_hours"] = hours

        return result

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve sensor readings"
        )


@app.get("/latest")
def get_latest_reading():
    try:

        response = table.query(
            KeyConditionExpression=Key("device_id").eq("ShedMonitor"),
            ScanIndexForward=False,
            Limit=1
        )

        readings = response.get("Items", [])

        if not readings:
            raise HTTPException(
                status_code=404,
                detail="No sensor readings found"
            )

        reading = readings[0]

        environmental_data = calculate_environment(
            reading["temperature"],
            reading["humidity"]
        )

        reading.update(environmental_data)

        return reading

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve latest sensor reading"
        )


@app.get("/outdoor/latest")
def get_latest_outdoor_reading():
    try:

        response = outdoor_table.query(
            KeyConditionExpression=Key("location_id").eq("Pontefract"),
            ScanIndexForward=False,
            Limit=1
        )

        readings = response.get("Items", [])

        if not readings:
            raise HTTPException(
                status_code=404,
                detail="No outdoor weather readings found"
            )

        return readings[0]

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve latest outdoor weather reading"
        )


@app.get("/outdoor/readings")
def get_outdoor_readings(
    limit: int = Query(default=24, ge=1, le=168),
    hours: int | None = Query(default=None, ge=1, le=168)
):
    try:

        if hours is not None:

            cutoff_time = (
                datetime.now(timezone.utc)
                - timedelta(hours=hours)
            )

            cutoff_iso = cutoff_time.strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            )

            readings = []
            last_key = None

            while True:

                query_parameters = {
                    "KeyConditionExpression": (
                        Key("location_id").eq("Pontefract")
                        & Key("timestamp_iso").gte(cutoff_iso)
                    ),
                    "ScanIndexForward": False
                }

                if last_key:
                    query_parameters["ExclusiveStartKey"] = last_key

                response = outdoor_table.query(**query_parameters)

                readings.extend(response.get("Items", []))

                last_key = response.get("LastEvaluatedKey")

                if not last_key:
                    break

        else:

            response = outdoor_table.query(
                KeyConditionExpression=Key("location_id").eq("Pontefract"),
                ScanIndexForward=False,
                Limit=limit
            )

            readings = response.get("Items", [])

        result = {
            "location_id": "Pontefract",
            "count": len(readings),
            "readings": readings
        }

        if hours is not None:
            result["period_hours"] = hours

        return result

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve outdoor weather readings"
        )


@app.get("/risk-analysis")
def get_risk_analysis(
    hours: int = Query(default=24, ge=1, le=168)
):
    try:

        cutoff_time = (
            datetime.now(timezone.utc)
            - timedelta(hours=hours)
        )

        cutoff_iso = cutoff_time.strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )

        readings = []
        last_key = None

        while True:

            query_parameters = {
                "KeyConditionExpression": (
                    Key("device_id").eq("ShedMonitor")
                    & Key("timestamp_iso").gte(cutoff_iso)
                ),
                "ScanIndexForward": True
            }

            if last_key:
                query_parameters["ExclusiveStartKey"] = last_key

            response = table.query(**query_parameters)

            readings.extend(response.get("Items", []))

            last_key = response.get("LastEvaluatedKey")

            if not last_key:
                break

        analysis = analyse_humidity_duration(readings)

        return {
            "device_id": "ShedMonitor",
            "period_hours": hours,
            "readings_analysed": len(readings),
            "humidity_analysis": analysis
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to perform humidity risk analysis"
        )


# Serve the ShedMonitor dashboard
app.mount(
    "/dashboard",
    StaticFiles(directory="static", html=True),
    name="dashboard"
)

