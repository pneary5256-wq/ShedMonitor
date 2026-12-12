import boto3
import json

dynamodb = boto3.resource(
    "dynamodb",
    region_name="eu-north-1"
)

table = dynamodb.Table("ShedMonitorReadings")

print("Connecting to ShedMonitor DynamoDB...")
print(f"Table: {table.name}")

try:
    response = table.scan(Limit=5)
    readings = response.get("Items", [])

    print("\nSuccessfully connected!")
    print(f"Retrieved {len(readings)} readings.\n")

    for reading in readings:
        print(json.dumps(reading, indent=4, default=str))
        print("-" * 40)

except Exception as error:
    print("\nConnection failed!")
    print(f"Error: {error}")