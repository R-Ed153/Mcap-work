import json
from datetime import datetime

from jsonReader import mcapSchemaReader


class Schema:
    def __init__(self, schemaId, name, schemaEncoding, data):
        self.schemaId = schemaId
        self.name = name
        self.schemaEncoding = schemaEncoding
        self.data = data

    # function to decode schema data
    def __repr__(self):
        return f"{self.schemaId}: schemaEncoding: {self.schemaEncoding}, name: {self.name}, schemaStructure: {self.data}"


class SchemaWriter(Schema):
    def __init__(self, name, schemaEncoding, mcapObject, data):
        super().__init__(
            schemaId=0,
            name=name,
            schemaEncoding=schemaEncoding,
            data=None,
        )
        self.mcapObject = mcapObject
        self.data = mcapSchemaReader(data)

        self.schemaId = self.registerSchema()

    def registerSchema(self):
        schemaId = self.mcapObject.register_schema(
            name=self.name,
            encoding=self.schemaEncoding,
            data=self._encodeSchema(),
        )
        return schemaId

    def _encodeSchema(self):
        return (json.dumps(mcapSchemaReader(self.data))).encode("utf-8")


class SchemaReader(Schema):
    def __init__(self, schemaId, name, schemaEncoding, data):
        super().__init__(
            schemaId=schemaId,
            name=name,
            schemaEncoding=schemaEncoding,
            data=None,
        )
        self.data = self.decodeSchemaData(schemaEncoding=schemaEncoding, data=data)

    def decodeSchemaData(self, schemaEncoding, data):
        if schemaEncoding in ("jsonschema"):
            definition = json.loads(data.decode("utf-8"))
        else:
            raise ValueError("This schema encoding is not yet supported")
        return definition


class Channel:
    def __init__(self, channelId, topic, messageEncoding, schemaDetails, metadata=None):
        self.channelId = channelId
        self.topic = topic
        self.messageEncoding = messageEncoding
        self.schemaDetails = schemaDetails
        self.metadata = metadata

    def get_topic(self):
        return self.topic

    def __repr__(self):
        return f"({self.channelId}: messageEncoding: {self.messageEncoding}, topic: {self.topic}, metadata: {self.metadata}, schemaDetails: {self.schemaDetails})"


class ChannelWriter(Channel):
    def __init__(
        self, topic, messageEncoding, mcapObject, schemaDetails, metadata=None
    ):
        super().__init__(
            topic=topic,
            messageEncoding=messageEncoding,
            schemaDetails=schemaDetails,
            channelId=0,
            metadata=metadata,
        )

        self.mcapObject = mcapObject
        self.channelId = self.registerChannel()

    def registerChannel(self):
        id = self.mcapObject.register_channel(
            topic=self.topic,
            message_encoding=self.messageEncoding,
            schema_id=self.schemaDetails["schemaId"],
        )
        return id


class ChannelReader(Channel):
    def __init__(self, channelId, topic, messageEncoding, schemaDetails, metadata=None):
        super().__init__(
            channelId=channelId,
            topic=topic,
            messageEncoding=messageEncoding,
            schemaDetails=schemaDetails,
            metadata=metadata,
        )


class Message:
    def __init__(
        self, channelId, sequence, log_time, publish_time, messageEncoding, data
    ):
        self.channelId = channelId
        self.sequence = sequence
        self.log_time = self.convertTime(log_time)
        self.publish_time = self.convertTime(publish_time)
        self.messageEncoding = messageEncoding
        self.data = self.decodeData(data)

    def decodeData(self, data):
        if self.messageEncoding == "json":
            return json.loads(data.decode("utf-8"))

    def convertTime(self, timestamp_ns):
        timestamp_s = timestamp_ns / 1e9

        return datetime.fromtimestamp(timestamp=timestamp_s)  # noqa: DTZ006

    def __repr__(self):
        return f"publish_time:{self.publish_time}, log_time: {self.log_time}, data:{self.data}"
