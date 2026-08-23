import os

from mcap.reader import make_reader

from utilities import ChannelReader, Message, SchemaReader

"""schema encoding/ message encoding/ decoder
ros1msg/ ros1/ mcap_ros1
ros2msg/ cdr/ mcap_ros2
protobuf/ protobuf/ mcap_protobuf
"""

inputFile = "./testingDatasets/mcapFiles/Weather Data.mcap"


class mcapReader:
    def __init__(self, mcapFile, messageEncoding):
        self.mcapFile = self.openfileStream(mcapFile)
        self.reader = make_reader(self.mcapFile)
        self.messageEncoding = messageEncoding
        self.initFileParameters()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if not self.mcapFile.closed:
            self.mcapFile.close()
        return False

    def openfileStream(self, filePath):
        if not os.path.isfile(filePath):
            raise FileNotFoundError(f"File {filePath} couldn't be found")
        if not os.access(filePath, os.R_OK):
            raise PermissionError(f"File {filePath} couldn't be opened.")
        if not filePath.endswith("mcap"):
            raise ValueError("This file only supports MCAP files")
        return open(filePath, "rb")

    # obtain the channels,schema of the file
    def initFileParameters(self):
        self.channelDict = {}
        self.schemaDict = {}
        summary = self.reader.get_summary()

        if summary:
            for schema in summary.schemas.values():
                self.schemaDict[schema.name] = SchemaReader(
                    schemaId=schema.id,
                    name=schema.name,
                    schemaEncoding=schema.encoding,
                    data=schema.data,
                )
            for channel in summary.channels.values():
                self.channelDict[channel.topic] = ChannelReader(
                    channelId=channel.id,
                    topic=channel.topic,
                    messageEncoding=channel.message_encoding,
                    schemaDetails={
                        "schemaId": channel.schema_id,
                        "schemaName": (summary.schemas[channel.schema_id]).name,
                    },
                )

            self.earliestLogTime = summary.statistics.message_start_time
            self.latestLogTime = summary.statistics.message_end_time

        else:
            for schema, channel, message in self.reader.iter_messages():
                if schema.name not in self.schemaDict:
                    self.schemaDict[schema.name] = SchemaReader(
                        schemaId=schema.id,
                        name=schema.name,
                        schemaEncoding=schema.encoding,
                        data=schema.data,
                    )
                if channel.topic not in self.channelDict:
                    self.channelDict[channel.topic] = ChannelReader(
                        channelId=channel.id,
                        topic=channel.topic,
                        messageEncoding=channel.message_encoding,
                        schemaDetails={
                            "schemaId": channel.schema_id,
                            "schemaName": next(
                                schemaName
                                for schemaName, schema in self.schemaDict.items()
                                if schema.schemaId == channel.schema_id
                            ),
                        },
                    )
                    if self.earliestLogTime is None:
                        self.earliestLogTime = message.log_time
                    self.latestLogTime = message.log_time

    def getMessageStream(
        self,
        startTime=None,
        endTime=None,
        reverser=False,
        topics=None,
    ):
        startTime = self.earliestLogTime if startTime == None else startTime
        endTime = self.latestLogTime if endTime == None else endTime
        for ___, ____, message in self.reader.iter_messages(
            start_time=startTime, end_time=endTime, topics=None, reverse=False
        ):
            yield self.decodeMessage(message)

    # accessor functions for the class
    def getChannelDict(self):
        return self.channelDict

    def getSchemaDict(self):
        return self.schemaDict

    def decodeMessage(self, message):
        if self.messageEncoding == "json":
            decodedMessage = Message(
                channelId=message.channel_id,
                sequence=message.sequence,
                log_time=message.log_time,
                publish_time=message.publish_time,
                messageEncoding=self.messageEncoding,
                data=message.data,
            )
        else:
            raise ValueError("This message Encoding is not yet supported.")

        return decodedMessage


# test script
if __name__ == "__main__":
    with mcapReader(inputFile, messageEncoding="json") as readerObject:
        # print(list(readerObject.schemaDict.values())[0])
        # print(readerObject.channelDict)
        for message in readerObject.getMessageStream():
            print(message)
