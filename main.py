# Code based largely on tutorial available at: https://RandomNerdTutorials.com/raspberry-pi-pico-bme280-micropython/
# Changes from tutorial are as follows:
# Changed pin configuration from GP4-GP5 to GP0-GP1.
# Driver is named bme280 rather than uppercase BME280
# Moved sensor initialisation outside the main loop to avoid repeatedly creating the sensor object.
# Removed Fahrenheit temperature conversion as the project uses Celsius measurements.
# Simplified the output by printing sensor readings directly rather than storing intermediate variables.
# Removed exception-handling code during initial hardware testing to simplify debugging and validation.

import network
import time
import ntptime
import ssl
import json

from machine import Pin, I2C
import bme280
from umqtt.simple import MQTTClient

# CONFIGURATION (WIFI DETAILS REDACTED)

WIFI_SSID = "INSERT HERE"
WIFI_PASSWORD = "INSERT HERE"

AWS_ENDPOINT = "a14i2d6vicsh5y-ats.iot.eu-north-1.amazonaws.com"
CLIENT_ID = "ShedMonitor"
MQTT_TOPIC = b"shed/monitor/data"

CERT_FILE = "ShedMonitor.cert.pem"
KEY_FILE = "ShedMonitor.private.key"
CA_FILE = "AmazonRootCA1.pem"

PUBLISH_INTERVAL = 60
RETRY_INTERVAL = 10
WIFI_TIMEOUT = 20
TIME_SYNC_INTERVAL = 86400

# GLOBAL OBJECTS

wlan = network.WLAN(network.STA_IF)

sensor = None
i2c = None
mqtt_client = None
last_time_sync = 0

# WI-FI CONNECTION

def connect_wifi():
    wlan.active(True)

    while not wlan.isconnected():

        print("Connecting to Wi-Fi...")

        try:
            wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        except Exception as error:
            print("Wi-Fi connection attempt:", error)

        start = time.ticks_ms()

        while not wlan.isconnected():
            if time.ticks_diff(time.ticks_ms(), start) >= WIFI_TIMEOUT * 1000:
                break

            time.sleep(1)

        if not wlan.isconnected():
            print("Wi-Fi connection failed.")
            print("Wi-Fi status:", wlan.status())

            try:
                wlan.disconnect()
            except Exception:
                pass

            time.sleep(RETRY_INTERVAL)

    print("Wi-Fi connected.")
    print("IP address:", wlan.ifconfig()[0])

# CLOCK SYNCHRONISATION

def sync_clock():
    global last_time_sync

    if (
        last_time_sync == 0
        or time.time() - last_time_sync >= TIME_SYNC_INTERVAL
    ):
        print("Synchronising clock...")

        ntptime.settime()

        last_time_sync = time.time()

        print("Clock synchronised.")

# SENSOR INITIALISATION

def initialise_sensor():
    global sensor, i2c

    print("Initialising BME280...")

    i2c = I2C(0, scl=Pin(1), sda=Pin(0))
    sensor = bme280.BME280(i2c=i2c)

    print("BME280 initialised.")


def read_sensor():
    global sensor

    if sensor is None:
        initialise_sensor()

    try:
        temperature = float(sensor.temperature.replace("C", ""))
        humidity = float(sensor.humidity.replace("%", ""))
        pressure = float(sensor.pressure.replace("hPa", ""))

        return temperature, humidity, pressure

    except Exception:
        sensor = None
        raise

# MQTT CONNECTION

def connect_mqtt():
    global mqtt_client

    print("Loading AWS certificates...")

    ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)

    ssl_context.load_cert_chain(CERT_FILE, KEY_FILE)
    ssl_context.load_verify_locations(CA_FILE)
    ssl_context.verify_mode = ssl.CERT_REQUIRED

    print("Connecting to AWS IoT Core...")

    new_client = MQTTClient(
        client_id=CLIENT_ID,
        server=AWS_ENDPOINT,
        port=8883,
        keepalive=120,
        ssl=ssl_context
    )

    new_client.connect()

    mqtt_client = new_client

    print("Connected to AWS IoT Core!")


def disconnect_mqtt():
    global mqtt_client

    if mqtt_client is not None:
        try:
            mqtt_client.disconnect()
        except Exception as error:
            print("MQTT disconnect:", error)

        mqtt_client = None


# MAIN MONITORING LOOP

def main():

    print("==============================")
    print("ShedMonitor starting...")
    print("==============================")

    while True:

        try:

            # Check Wi-Fi
            if not wlan.isconnected():
                disconnect_mqtt()
                connect_wifi()

            # Synchronise time for secure AWS connection
            sync_clock()

            # Reconnect MQTT if necessary
            if mqtt_client is None:
                connect_mqtt()

            # Read environmental measurements
            temperature, humidity, pressure = read_sensor()

            # Generate UTC timestamp
            current_time = time.gmtime()

            timestamp_iso = (
                "{:04d}-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}Z"
            ).format(
                current_time[0],
                current_time[1],
                current_time[2],
                current_time[3],
                current_time[4],
                current_time[5]
            )

            # Prepare sensor message
            sensor_data = {
                "device_id": "ShedMonitor",
                "temperature": temperature,
                "humidity": humidity,
                "pressure": pressure,
                "timestamp_iso": timestamp_iso
            }

            message = json.dumps(sensor_data)

            print("\nPublishing:")
            print(message)

            # Publish to AWS
            mqtt_client.publish(MQTT_TOPIC, message)

            print("Published successfully.")

            time.sleep(PUBLISH_INTERVAL)

        except Exception as error:

            print("\nShedMonitor encountered an error:")
            print(error)

            disconnect_mqtt()

            print("Retrying in", RETRY_INTERVAL, "seconds...")
            time.sleep(RETRY_INTERVAL)


# START PROGRAMME

try:
    main()

except KeyboardInterrupt:
    print("\nManual stop requested.")
    disconnect_mqtt()
    print("ShedMonitor stopped.")
