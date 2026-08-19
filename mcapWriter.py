import json
from datetime import datetime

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
                        mcapObject=writer, jsonObject=obj, encoding=self.schemaEncoding
                    )

                if obj["channel"] not in self.channelDict:
                    self.registerChannel(
                        topic=obj["channel"],
                        encoding=self.messageEncoding,
                        mcapObject=writer,
                        schemaId=self.schemaDict[obj["schema"]].schemaId,
                    )

                recordTime = obj["timestamp"].strptime("%d-%m-%Y_%H:%M%:%S")
                writer.add_message(
                    channel_id=self.channelDict[obj["channel"]].channelId,
                    log_time=self.convert_to_ns(recordTime),
                    publish_time=self.convert_to_ns(datetime.now().astimezone()),
                    data=line.encode("utf-8"),
                )
            writer.finish()

    def registerSchema(self, mcapObject, encoding, jsonObject):
        new_schema = SchemaWriter(
            name=jsonObject["schema"],
            encoding=encoding,
            mcapObject=mcapObject,
            data=jsonObject["message"],
        )
        self.schemaDict[jsonObject["schema"]] = new_schema

    def registerChannel(self, topic, encoding, schemaId):
        new_channel = Channel(
            topic=topic,
            encoding=encoding,
            schemaId=schemaId,
        )
        self.schemaDict[topic] = new_channel

    def convert_to_ns(self, datetimeObj):
        return datetimeObj.timestamp() * 1e9


class Channel:
    def __init__(self, topic, encoding, schemaId=0):
        self.topic = topic
        self.encoding = encoding
        self.schemaId = schemaId

    def registerChannel(self):
        id = self.mcapObject.register_channel(
            topic=self.topic, messageEncoding=self.encoding, schemaId=self.schemaId
        )
        return id


if __name__ == "__main__":
    print(datetime.now().astimezone().tzinfo)
