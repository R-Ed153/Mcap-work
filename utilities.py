import json

from jsonReader import mcapSchemaReader


class Schema:
    def __init__(self, id, name, encoding, data):
        self.id = id
        self.name = name
        self.encoding = encoding
        self.data = data

    # function to decode schema data
    def __repr__(self):
        return f"{self.id}: {self.encoding}, {self.name}, {self.data}"


class SchemaWriter(Schema):
    def __init__(self, name, encoding, mcapObject, data):
        super().__init__(
            id=self.registerSchema(),
            name=name,
            encoding=encoding,
            data=mcapSchemaReader(data),
        )
        self.mcapObject = mcapObject

    def registerSchema(self):
        schemaId = self.mcapObject.register_schema(
            name=self.name,
            encoding=self.encoding,
            data=json.dumps(self._encodeSchema(self.schemaStructure)),
        )
        return schemaId

    def _encodeSchema(self):
        return mcapSchemaReader(self.schemaStructure).encode("utf-8")


class SchemaReader(Schema):
    def __init__(self, id, name, encoding, data):
        super().__init__(
            id=id,
            name=name,
            encoding=encoding,
            data=self.decodeSchemaData(data, encoding),
        )

    def decodeSchemaData(self, data, encoding):
        if encoding in ("ros2msg", "ros1msg", "omgidl", "jsonschema"):
            definition = data.decode("utf-8")
            if encoding == "jsonchema":
                definition = json.loads(definition)
        return definition


class Channel:
    def __init__(self, id, topic, message_encoding, schema_id, metadata=None):
        self.id = id
        self.topic = topic
        self.message_encoding = message_encoding
        self.schema_id = schema_id
        self.metadata = metadata

    def get_topic(self):
        return self.topic

    def __repr__(self):
        return f"{self.id}: {self.message_encoding}, {self.topic}"
