# ShedMonitor

A cloud-based environmental monitoring system designed to monitor damp and mould conditions in a garden shed.

A Raspberry Pi Pico WH with a BME280 sensor collects indoor temperature, humidity and pressure readings, which are transmitted to AWS using MQTT. Outdoor weather data is retrieved hourly from Open-Meteo. Both datasets are stored in Amazon DynamoDB and accessed through a Python FastAPI application.

The web dashboard displays indoor and outdoor conditions, environmental indicators and historical charts.

**Live Dashboard:** [View ShedMonitor](https://sh-fc4d52de81d44b6f8fa30107d366e1be.ecs.eu-north-1.on.aws/dashboard/)

## Technologies

- **Hardware:** Raspberry Pi Pico WH, BME280
- **Device:** MicroPython, MQTT
- **Cloud:** AWS IoT Core, DynamoDB, Lambda, EventBridge
- **Backend:** Python, FastAPI, Boto3
- **Dashboard:** HTML, CSS, JavaScript, Chart.js
- **Deployment:** Docker, Amazon ECR, ECS Express Mode, AWS Fargate

## Repository Structure

| File / Folder | Description |
|---|---|
| `app.py` | FastAPI application and API endpoints |
| `environment.py` | Environmental calculations |
| `risk_analysis.py` | Humidity-duration analysis |
| `static/` | Web dashboard |
| `firmware/` | Raspberry Pi Pico MicroPython firmware and sensor driver |
| `weather-lambda/` | AWS Lambda weather collection function |
| `test_*.py` | Supporting test scripts |
| `Dockerfile` | Container configuration |
| `requirements.txt` | Python dependencies |

## API Endpoints

| Endpoint | Purpose |
|---|---|
| `/latest` | Latest indoor reading |
| `/readings` | Historical indoor readings |
| `/outdoor/latest` | Latest outdoor reading |
| `/outdoor/readings` | Historical outdoor readings |
| `/dashboard/` | Web dashboard |

## Deployment

The FastAPI application is containerised using Docker, stored in Amazon ECR and deployed through Amazon ECS Express Mode using AWS Fargate.

AWS resources are managed separately and are not automatically recreated from this repository.

## Notes

This project is a prototype. Environmental thresholds are provisional and should not be treated as a definitive mould-risk assessment.

Device credentials, AWS private keys and Wi-Fi passwords are excluded from the repository.
