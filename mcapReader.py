import os

from mcap.reader import make_reader

"""schema encoding/ message encoding/ decoder
ros1msg/ ros1/ mcap_ros1
ros2msg/ cdr/ mcap_ros2
protobuf/ protobuf/ mcap_protobuf
"""

inputFile = "./testingDatasets/mcapFiles/Weather Data.mcap"


class mcapReader:
    def __init__(self, mcapFile):
        self.mcapFile = self.openfileStream(mcapFile)
        self.reader = make_reader(self.mcapFile)
        self.initFileParameters()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.mcapFile.close()
        return False

    def openfileStream(self, filePath):
        if not os.path.isfile(filePath):
            raise FileNotFoundError(f"File {filePath} couldn't be found")
        if not os.access(filePath, os.R_OK):
            raise PermissionError(f"File {filePath} couldn't be opened.")
        return open(filePath, "rb")

    # obtain the channels,schema of the file
    def initFileParameters(self):
        self.channelDict = {}
        self.schemaDict = {}
        summary = self.reader.get_summary()

    # accessor functions for the class
    def getTopicList(self):
        return list(self.channelDict.keys())

    def getChannelDict(self):
        return self.channelDict

    def getSchemaDict(self):
        return self.schemaDict

    def decodeMessage(self, channelList=None, topicList=None):
        pass


# test script
if __name__ == "__main__":
    with mcapReader(inputFile) as readerObject:
        # print(list(readerObject.schemaDict.values())[0])
        print(readerObject.channelDict)
