import configparser

class ReadConfigFile(object):
    """Description: Read config file
    Parameter:
        conf_file: The data file path.
    Return {'section1':{'key1':'value1', 'key2':'value2'}, 'section2':{'key1':'value1', 'key2':'value2'}}
    """
    def getConfigData(self, conf_file):
        cf = configparser.RawConfigParser()
        cf.read(conf_file)
        sections = cf.sections()
        data = {}
        for section in sections:
            data[section] = {}
            items = cf.items(section)
            for key,val in items:
                data[section][key] = val
        return data
