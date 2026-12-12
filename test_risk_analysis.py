
from risk_analysis import analyse_humidity_duration


# Simulated readings, one minute apart
test_readings = [
    {"timestamp_iso": "2026-10-30T10:00:00Z", "humidity": 65},
    {"timestamp_iso": "2026-10-30T10:01:00Z", "humidity": 66},
    {"timestamp_iso": "2026-10-30T10:02:00Z", "humidity": 68},
    {"timestamp_iso": "2026-10-30T10:03:00Z", "humidity": 72},
    {"timestamp_iso": "2026-10-30T10:04:00Z", "humidity": 75},
    {"timestamp_iso": "2026-10-30T10:05:00Z", "humidity": 55},
    {"timestamp_iso": "2026-10-30T10:06:00Z", "humidity": 65},
    {"timestamp_iso": "2026-10-30T10:07:00Z", "humidity": 66}
]


results = analyse_humidity_duration(test_readings)

print("Humidity duration analysis:")
print(results)
