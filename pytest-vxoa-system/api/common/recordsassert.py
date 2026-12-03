# ****************************************************************************
# 
# Do some operations or assertions on 2-dimention list.
#
#*****************************************************************************
import datetime

def listsToSet(list_of_lists):
    """
    Convert a list of lists to a set
    list_of_lists: a list of lists like [[1], [2], [3]]
    return: a set
    """
    return set(tuple(x) for x in list_of_lists)

def assertInserted(records_before, records_after, record):
    """
    records_before: records before insert
    records_after: records after insert
    record: the record inserted
    return:True/False
    """
    s_before = listsToSet(records_before)
    s_after = listsToSet(records_after)
    s_record = listsToSet(record)
    return (s_after - s_before) == s_record

def assertDeleted(records_before, records_after, record):
    """
    records_before: records before delete
    records_after: records after delete
    record: the record delete
    return:True/False
    """
    s_before = listsToSet(records_before)
    s_after = listsToSet(records_after)
    s_record = listsToSet(record)
    return (s_before - s_after) == s_record

def assertModified(records_before, records_after, record_before, record_after):
    """
    records_before: records before modify
    records_after: records after modify
    record_before: the record before modify
    record_after: the record after modify
    return:True/False
    """
    s_before = listsToSet(records_before)
    s_after = listsToSet(records_after)
    s_record_before = listsToSet(record_before)
    s_record_after = listsToSet(record_after)
    return ((s_before ^ s_after) & s_before == s_record_before and 
            (s_before ^ s_after) & s_after == s_record_after)

def assertRecordsEqual(records1, records2):
    """
    Compare 2 sets of records are equal
    records1,records2: records returned by doJsonSQL() or from web UI,
                       should be list of lists
    return:Trun/False
    """
    s1 = listsToSet(records1)
    s2 = listsToSet(records2)
    return s1 == s2

def selColumns(orig_list, columns):
    """Select some columns from a two-dimensional list.
       Parameter columns is a list who tells the function which columns will be selected from the list orig_list.
       Fox example, if columns is "l2 = [2, 0]", it means to select the third and first columns from list orig_list.
    """
    new_list = []
    for row in orig_list:
        new_row = []
        for i in columns:
            new_row.append(row[int(i)])
        new_list.append(new_row)
    return new_list


def dataFormatConvertor(table, dtype, cols, before='', after=''):
    """
    Convert data format for table report.
    table: A two-dimensional list. E.g. [[a,b], [c,d]]
    dtype: Data type. So far, it supports 4 types: 'trim', 'time', 'word', 'string'.
    cols: List of columns.
    before: Format before convertion.
    after: Format after convertion.
    e.g. Time: before '%a, %d %b %Y %H:%M:%S GMT', after '%Y-%m-%d %H:%M:%S' 
         Word: before ['yes', 'no'], after [1, 0]
    return: A list after convertion.
    """
    # Transpose rows to columns
    table_new = list(map(list, list(zip(*table))))
    if dtype == 'trim':
        for i in cols:
            data_list = table_new[int(i)]
            table_new[int(i)] = [str.strip(x) for x in data_list]
    elif dtype == 'time':
        for i in cols:
            data_list = table_new[int(i)]
            table_new[int(i)] = [datetime.datetime.strptime(x, before).strftime(after) for x in data_list]
    elif dtype == 'word':
        for i in cols:
            data_list = table_new[int(i)]
            table_new[int(i)] = [after[before.index(x)] for x in data_list]
    elif dtype == 'string':
        for i in cols:
            data_list = table_new[int(i)]
            table_new[int(i)] = [str(x) for x in data_list]
    else:
        pass
    # Transpose columns to rows
    return list(map(list, list(zip(*table_new))))
