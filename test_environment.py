
from environment import calculate_environment

# Example using the latest ShedMonitor reading
temperature = 19.96
humidity = 49.89

result = calculate_environment(temperature, humidity)

print("ShedMonitor Environmental Calculations")
print("--------------------------------------")
print(f"Temperature: {temperature} °C")
print(f"Relative Humidity: {humidity} %")
print(f"Dew Point: {result['dew_point']} °C")
print(f"Absolute Humidity: {result['absolute_humidity']} g/m³")
