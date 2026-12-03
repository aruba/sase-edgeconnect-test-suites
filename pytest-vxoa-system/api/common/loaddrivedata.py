from api.common.loadcsvfile import ReadCSVDataFile,ReadCSVConfigFile
from api.common.loadconfigfile import ReadConfigFile
import re
import lab_credentials

_LAB_PLACEHOLDER = re.compile(r'<lab:([a-z0-9_]+)>')

class LoadDriveData(object):
    """
    Load driven data for test cases
    """
    DRVDATA = None
    DATAFILE = None
    UIELEMENT = None
    
    @classmethod
    def getDriveData(cls, datafile):
        """
        datafile: test data file
        File format:
            key1,value11,value12
            key2,value21,value22
        A value of the form <lab:NAME> is replaced with lab_credentials.get(NAME).
        Return: {'key1':['value11','value12'], 'key2':['value21','value22']}
        """
        if LoadDriveData.DATAFILE != datafile:
            LoadDriveData.DRVDATA = cls._resolve_placeholders(ReadCSVDataFile(datafile))
            LoadDriveData.DATAFILE = datafile
        return 	LoadDriveData.DRVDATA

    @staticmethod
    def _resolve_placeholders(reader):
        for key, values in reader.data.items():
            reader.data[key] = [_resolve(v) for v in values]
        return reader

def _resolve(value):
    if not isinstance(value, str):
        return value
    return _LAB_PLACEHOLDER.sub(lambda m: lab_credentials.get(m.group(1)), value)
    
    @classmethod
    def getElementData(cls):
        """
        Return {'section1':{'key1':'value1', 'key2':'value2'}, 'section2':{'key1':'value1', 'key2':'value2'}}
        """
        if not LoadDriveData.UIELEMENT:
            ui_file = ReadCSVConfigFile("config.csv")["ui_elements"]
            LoadDriveData.UIELEMENT = ReadConfigFile().getConfigData(ui_file)
        return 	LoadDriveData.UIELEMENT
        
        
