from mcap.reader import make_reader
from mcap_protobuf.decoder import DecoderFactory as ProtobufDecoderFactory
from mcap_ros1.decoder import DecoderFactory as Ros1DecoderFactory
from mcap_ros2.decoder import DecoderFactory as Ros2DecoderFactory

from utilities import Channel, SchemaReader

"""schema encoding/ message encoding/ decoder
ros1msg/ ros1/ mcap_ros1
ros2msg/ cdr/ mcap_ros2
protobuf/ protobuf/ mcap_protobuf
"""

inputFile = "./mcap_dataset/Visual_Challenge_0.mcap"


class mcapReader:
    def __init__(self, mcapFile, mode="rb"):
        self.mcapFile = open(mcapFile, mode)
        self.reader = make_reader(
            self.mcapFile,
            decoder_factories=[
                Ros1DecoderFactory(),
                Ros2DecoderFactory(),
                ProtobufDecoderFactory(),
            ],
        )
        self.initFileParameters()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.mcapFile.close()

    def __del__(self):
        if self.mcapFile:
            self.mcapFile.close()

    # obtain the channel,schema,topics of the file
    def initFileParameters(self):
        self.channelDict = {}
        self.schemaDict = {}
        self.topicList = []
        summary = self.reader.get_summary()
        if summary:
            for channel in summary.channels.values():
                self.channelDict[channel.id] = Channel(
                    id=channel.id,
                    topic=channel.topic,
                    message_encoding=channel.message_encoding,
                    schema_id=channel.schema_id,
                    metadata=channel.metadata,
                )
            for schema in summary.schemas.values():
                self.schemaDict[schema.id] = SchemaReader(
                    id=schema.id,
                    name=schema.name,
                    encoding=schema.encoding,
                    data=schema.data,
                )

        else:
            for schema, channel, message in self.reader.iter_decoded_messages():
                self.schemaDict[schema.id] = SchemaReader(
                    id=schema.id, name=schema.name, encoding="jsonschema"
                )

                self.channelDict[channel.id] = Channel(
                    id=channel.id,
                    topic=channel.topic,
                    message_encoding=channel.message_encoding,
                    schema_id=channel.schema_id,
                    metadata=channel.metadata,
                )

        for channel in self.channelDict.values():
            if channel.topic not in self.topicList:
                self.topicList.append(channel.topic)

    # accessor functions for the class
    def getTopicList(self):
        return self.topicList

    def getChannelDict(self):
        return self.channelDict

    def getSchemaDict(self):
        return self.schemaDict

    def decodeMessage(self, channelList=None, topicList=None):
        pass


# test script
if __name__ == "__main__":
    with mcapReader(inputFile) as readerObject:
        readerObject = mcapReader("./mcap_dataset/Visual_Challenge_0.mcap")
        print(list(readerObject.schemaDict.values())[0])
        # print(readerObject.channelDict)
