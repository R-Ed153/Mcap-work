import csv
import json
from datetime import datetime


def splitTimeRange(startTime, endTime, periods):
    timeDelta = endTime - startTime
    interval = timeDelta / periods

    while startTime <= endTime:
        yield startTime.timestamp()
        startTime += interval


with (
    open("weather-data/Weather Data.json", mode="w") as outputFile,
    open("weather-data/Weather Data.csv", mode="r", newline="") as inputFile,
):
    reader = csv.reader(inputFile)
    header = next(reader)
    print(header)
    counter = False
    publishTime = splitTimeRange(
        startTime=datetime(2024, 1, 1, 00, 00, 00),  # noqa: DTZ001
        endTime=datetime(2025, 12, 12, 11, 59, 59),  # noqa: DTZ001
        periods=400,
    )
    outputFile.write("[")
    for row in reader:
        entry = {
            "schema": "WeatherData",
            "channel": "/WeatherSensors",
            "data": {},
            "log_time": next(publishTime),
        }
        for index, item in enumerate(row):
            entry["data"][header[index]] = item

        print(entry)
        if not counter:
            outputFile.write(json.dumps(entry))
            counter = True
        else:
            outputFile.write("," + json.dumps(entry))

    outputFile.write("]")
