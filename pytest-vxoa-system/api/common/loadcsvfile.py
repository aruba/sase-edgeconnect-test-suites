import csv

import re

import lab_credentials

_LAB_PLACEHOLDER = re.compile(r'<lab:([a-z0-9_]+)>')


def _resolve_lab(value):
    return _LAB_PLACEHOLDER.sub(lambda m: lab_credentials.get(m.group(1)), value)


class ReadCSVConfigFile(object):
    """
    Read CSV config file
    CSV file format:
        key1,value1
        key2,value2
    Return {'key1':'value1', 'key2':'value2'}
    """
    def __init__(self, csvfile):
        """
        csvfile: csv file name
        """
        self.config = {}
        f = open(csvfile, "r+", encoding='utf-8')
        self.reader = csv.reader(f)
        for row in self.reader:
            if len(row) == 2 and row[0].find("#") != 0:
                self.config[row[0]] = _resolve_lab(row[1])
        f.close()

    def __getitem__(self,key):
        return self.config[key]

class ReadCSVDataFile(object):
    """
    Read CSV data file
    CSV file format:
        key1,value11,value12
        key2,value21,value22
    Return {'key1':['value11','value12'], 'key2':['value21','value22']}
    """
    def __init__(self, csvfile):
        """
        csvfile: csv file name
        """
        self.data = {}
        f = open(csvfile, "r+", encoding='utf-8')
        self.reader = csv.reader(f)
        for row in self.reader:
            if len(row) >= 2 and row[0].find("#") != 0:
                self.data[row[0]] = row[1:]
        f.close()

    def __getitem__(self,key):
        return self.data[key]
