import json

jsonToPythonTypes = {
    "object": dict,
    "array": list,
    "string": str,
    "numbers": [float, int],
}

filenames = [
    "nepse-listed-companies-2021",
    "nobel-prize-winners-by-year",
    "oscar-best-picture-award-winners",
    "premier-league-points-table",
    "world-population-by-country-2020",
]
fileDir = "free-json-datasets-master/datasets"


def read_json_stream(stream):
    for line in stream():
        yield json.loads(line)


def read_json_file(fileDescriptor):
    data = json.load(fileDescriptor)
    return data


def getJSONType(pythonValue):
    if type(pythonValue) == str:
        return "string"
    elif isinstance(pythonValue, (float, int)):
        return "number"


def mcapSchemaReader(jsonObject):
    schema = {"type": "object", "properties": {}}
    for key, value in jsonObject.items():
        if type(value) == dict:
            schema["properties"][key] = mcapSchemaReader(value)
        elif type(value) == list:
            valueList = value
            valueType = type(valueList[0])
            print(valueList)
            for item in valueList:
                if isinstance(item, (list, dict)):
                    raise (
                        TypeError("Schema reader only supports primitives in lists!")
                    )

                else:
                    if type(item) != valueType:
                        raise (
                            TypeError("Items in a list array must be of the same type")
                        )
                    else:
                        schema["properties"][key] = {
                            "type": "array",
                            "items": {
                                "type": "string" if type(item) == "string" else "number"
                            },
                        }

        else:
            schema["properties"][key] = {
                "type": "string" if type(value) == "string" else "number"
            }

    return schema


if __name__ == "__main__":
    jsonDataSample = []
    with open(f"{fileDir}/{filenames[2]}.json", "r") as jsonData:
        jsonDataSample = read_json_file(jsonData)
    print(jsonDataSample[10])

    # print(type(jsonDataSample[0]) == dict)
    # print(isinstance(jsonDataSample[0], dict))
    testDict = {
        "temp": 10,
        "coordinates": {"x": 10, "y": 20.5, "z": 30},
        "obj_size": [32.8, 54.5],
    }

    print(mcapSchemaReader(testDict))
