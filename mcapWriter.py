import json
from datetime import datetime

import ijson
from mcap.writer import Writer

from utilities import SchemaWriter


class mcapWriter:
    def __init__(
        self,
        outputFilename,
        inputStream,
    ):
        self.outputFilename = outputFilename
        self.inputStream = inputStream
        self.schemaEncoding = "jsonschema"
        self.messageEncoding = "json"
        self.channelDict = {}
        self.schemaDict = {}

        # self.outputFileDescriptor= open(outputFilename, "wb")

    def writeFile(self):
        with open(self.outputFilename, "wb") as f:
            writer = Writer(f)
            writer.start()

            for line in self.inputStream:
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)

                if obj["schema"] not in self.schemaDict:
                    self.registerSchema(
                        mcapObject=writer,
                        jsonObject=obj,
                        schemaEncoding=self.schemaEncoding,
                    )

                if obj["channel"] not in self.channelDict:
                    self.registerChannel(
                        topic=obj["channel"],
                        messageEncoding=self.messageEncoding,
                        mcapObject=writer,
                        schemaId=self.schemaDict[obj["schema"]].schemaId,
                    )

                writer.add_message(
                    channel_id=self.channelDict[obj["channel"]].channelId,
                    log_time=self.convert_to_ns(float(obj["log_time"])),
                    publish_time=self.convert_to_ns(
                        datetime.now().astimezone().timestamp()
                    ),
                    data=json.dumps(obj["message"]).encode("utf-8"),
                )
            writer.finish()

    def registerSchema(self, mcapObject, schemaEncoding, jsonObject):
        new_schema = SchemaWriter(
            name=jsonObject["schema"],
            schemaEncoding=schemaEncoding,
            mcapObject=mcapObject,
            data=jsonObject["message"],
        )
        self.schemaDict[jsonObject["schema"]] = new_schema

    def registerChannel(self, topic, messageEncoding, mcapObject, schemaId):
        new_channel = Channel(
            topic=topic,
            messageEncoding=messageEncoding,
            mcapObject=mcapObject,
            schemaId=schemaId,
        )
        self.channelDict[topic] = new_channel

    def convert_to_ns(self, datetimeObj):
        return int(datetimeObj * 1e9)


class Channel:
    def __init__(self, topic, messageEncoding, mcapObject, schemaId=0):
        self.topic = topic
        self.messageEncoding = messageEncoding
        self.mcapObject = mcapObject
        self.schemaId = schemaId
        self.channelId = self.registerChannel()

    def registerChannel(self):
        id = self.mcapObject.register_channel(
            topic=self.topic,
            message_encoding=self.messageEncoding,
            schema_id=self.schemaId,
        )
        return id


# test functions (to be deleted):
def JSONStreamProvider(inputFilename, fileMode):
    """converts a JSON file to a data stream"""
    with open(inputFilename, fileMode) as inputFileStream:
        parser = ijson.items(inputFileStream, "item")
        for line in parser:
            yield (json.dumps(line, default=str))


if __name__ == "__main__":
    inputFileStream = JSONStreamProvider(
        "testingDatasets/weather-data/Weather Data.json", "r"
    )

    mcapWriterTest = mcapWriter(
        outputFilename="testingDatasets/mcapFiles/Weather Data.mcap",
        inputStream=inputFileStream,
    )
    mcapWriterTest.writeFile()
    # print(next(inputFileStream))
# mcapWriter()
