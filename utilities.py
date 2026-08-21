import json

from jsonReader import mcapSchemaReader


class Schema:
    def __init__(self, id, name, schemaEncoding, data):
        self.schemaId = id
        self.name = name
        self.schemaEncoding = schemaEncoding
        self.data = data

    # function to decode schema data
    def __repr__(self):
        return f"{self.schemaId}: {self.schemaEncoding}, {self.name}, {self.data}"


class SchemaWriter(Schema):
    def __init__(self, name, schemaEncoding, mcapObject, data):
        super().__init__(
            id=0,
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
        return json.dumps(mcapSchemaReader(self.data)).encode("utf-8")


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
    def __init__(self, id, topic, encoding, schema_id, metadata=None):
        self.id = id
        self.topic = topic
        self.encoding = encoding
        self.schema_id = schema_id
        self.metadata = metadata

    def get_topic(self):
        return self.topic

    def __repr__(self):
        return f"{self.id}: {self.message_encoding}, {self.topic}"
