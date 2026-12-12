# Raspberry Pi Pico WH Firmware

This directory contains the MicroPython firmware for the ShedMonitor environmental monitoring device.

The hardware consists of a Raspberry Pi Pico WH connected to a BME280 environmental sensor. It collects temperature, humidity and pressure readings and transmits the data to AWS IoT Core using MQTT over Wi-Fi.

## Files

| File | Description |
|---|---|
| `main.py` | Primary device firmware, responsible for collecting sensor readings and publishing them to AWS IoT Core. |
| `aws_sensor_main.py` | Alternative AWS-connected sensor implementation retained as part of the project development. |
| `bme280.py` | MicroPython driver for communicating with the BME280 sensor. |

## Dependencies

The firmware uses MicroPython, the BME280 driver and the `umqtt.simple` MQTT client library. It also uses the Pico's network, SSL and machine modules for wireless connectivity, secure communication and hardware access.

## AWS Connectivity and Security

The device connects to AWS IoT Core using MQTT with TLS authentication. The required AWS certificates and private key are provisioned directly onto the Raspberry Pi Pico and are intentionally excluded from this repository.

Wi-Fi credentials and other device-specific configuration must be supplied locally when configuring the firmware. 
