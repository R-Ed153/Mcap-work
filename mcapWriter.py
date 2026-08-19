import json

from mcap.writer import Writer

from jsonReader import mcapSchemaReader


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
                    self.registerSchema(mcapObject=writer, jsonObject=obj)

                timestamp = obj["timestamp"]
                writer.add_message(
                    channel_id=self.channelDict["channel"].channelId,
                    log_time=timestamp,
                    publish_time=timestamp,
                    data=line.encode("utf-8"),
                )
            writer.finish()

    def registerSchema(self, mcapObject, jsonObject):
        new_schema = Schema(
            jsonObject, encoding=self.schemaEncoding, mcapObject=mcapObject
        )
        self.schemaDict[jsonObject["schema"]] = new_schema

    def registerChannel(self, topic, mcapObject, schemaId, jsonObject):
        new_channel = Channel(
            topic=topic,
            encoding=self.messageEncoding,
            mcapObject=mcapObject,
            schemaId=schemaId,
        )
        self.schemaDict[jsonObject["channel"]] = new_channel


class Schema:
    def __init__(self, encoding, jsonObject, mcapObject):
        self.name = jsonObject["schema"]
        self.encoding = encoding
        self.schemaStructure = mcapSchemaReader(self.jsonObject).encode("utf-8")
        self.mcapObject = mcapObject
        self.schemaId = self.registerSchema()

    def get_id(self):
        return self.id

    def registerSchema(self):
        id = self.mcapObject.register_schema(
            name=self.name,
            encoding=self.encoding,
            data=json.dumps(self.schemaStructure),
        )
        return id


class Channel:
    def __init__(self, topic, encoding, jsonObject, mcapObject, schemaId=0):
        self.topic = topic
        self.encoding = encoding
        self.jsonObject = jsonObject
        self.mcapObject = mcapObject
        self.schemaId = schemaId

    def registerChannel(self):
        id = self.mcapObject.register_channel(
            topic=self.topic, messageEncoding=self.encoding, schemaId=self.schemaId
        )
        return id
