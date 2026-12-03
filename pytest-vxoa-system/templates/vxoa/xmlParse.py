'''
Created on 11/04/2020

@author: author@example.com
'''
import xml.etree.ElementTree as ET
import json

'''
ElementTree package is should be installed on m/c
parse xml and extract cflows
'''


def getflowFromXml(xmlFile):
    '''
    parse xml and extract cflows
    :param xmlFile:
    :return:
    '''
    '''
       [
         {
          'packet_number': '4',
          'cflow_version' : '10',
          'cflow_len':
          'cflow_timestamp':
          'cflow_sequence':
          'cflow_od_id:'
          'Set' : [{'Set1': {'flow_set_id': '',
                                                 'Flows': { '1': {f1,f2,f3},'2': {f1,f2,f3}}}, '3': {f1,f2,f3},'4': {f1,f2,f3}}} }, 
                           {'Set2': {'flow_set_id': '',
                                                 'Flows': { '1': {f1,f2,f3},'2': {f1,f2,f3}}} }
                  ]
         }
       ]

    '''
    y = ''
    tree = ET.parse(xmlFile)
    root = tree.getroot()
    pktList = []
    for pckt in root:
        for proto in pckt:
            pktdict = {}
            if proto.attrib['name'] == 'frame':
                for fields in proto:
                    if fields.attrib['name'] == 'frame.number':
                        frameNo = fields.get('showname')
            if proto.attrib['name'] == 'cflow':
                set_dict = {}
                pktdict['Set'] = {}
                for fields in proto:
                    '''
                    Set dict for storing all the sets in packets
                    set_dict={}
                    <field name="" show="Set 1 [id=769] (11 flows)" size="1324" pos="58"
                    This is the entry point for the Set
                    Loop on sets field to find the flows/pdu inside
                    '''
                    if (fields.attrib['name'] == '') and ('set' in fields.attrib['show'].lower()):
                        #Extracting SetID
                        setId = str(fields.attrib['show'].split(' ')[1]) + str(fields.attrib['show'].split(' ')[2])
                        #set_dict['setId'] = setId
                        #set_dict['Flows'] = {}
                        flows ={}
                        for set_fields in fields:
                            #<field name="" show="Flow 1" size="60" pos="62"
                            #flowdict for storing all flow info in set
                            #Loop on flows to find attrib in flows
                            if (set_fields.attrib['name'] == '') and ('flow' in set_fields.attrib['show'].lower()) :
                                flowdict ={}
                                #Extracting flow IDs
                                flId = set_fields.attrib['show']
                                for flow_fields in set_fields:
                                     if 'enterprise' in  flow_fields.get('name').lower():
                                          flowdict[flow_fields.attrib['showname']] = flow_fields.attrib.get('value')
                                     else:
                                         flowdict[flow_fields.attrib['name']] = flow_fields.attrib.get('show')
                                #set_dict['Flows'].update({flId:flowdict})
                                flows.update({flId:flowdict})
                            else:
                                #Extarcting Flowsetids,flowsetlenght
                                set_dict[set_fields.attrib['name']]=set_fields.attrib['show']
                        #print set_dict
                        #y = json.dumps(set_dict)
                        #pktdict['Set'] = set_dict

                        pktdict['Set'].update({setId.split('[')[1].split(']')[0]:flows})
                    else:
                        pktdict[fields.attrib['name']]=fields.attrib['show']
                    pktdict['Frame'] = frameNo
                    #pktdict['Set'] = set_dict
                    #pktdict['Set'].update({setId: flows})
                pktList.append(pktdict)
                #Reading data in json format
                y = json.dumps(pktList)


    print(pktList)

    f = open('auto.json','w')
    f.write(str(y))
    f.close()
    return pktList


def getflows(xmlFile,srcIp,dstIp,temp_id= 'id=768'):
    '''
    get cflow for given scrIp/dstIP
    :param xmlFile:
    :param srcIp:
    :param dstIp:
    :return:
    '''
    pktList = getflowFromXml(xmlFile)
    value ={}
    finalList =[]
    for pck in pktList:
        if temp_id not in pck['Set']:
            continue
        for flowno,val in list(pck['Set'][temp_id].items()):
            if 'cflow.srcaddr' in list(val.keys()):
                if ((val['cflow.srcaddr'] == srcIp) and (val['cflow.dstaddr'] == dstIp)) or ((val['cflow.srcaddr'] == dstIp) and (val['cflow.dstaddr'] == srcIp)):
                    if (val['cflow.packets'] !='0'):
                        res_str = '' + pck['Frame'] + ','+ flowno + ',' + val['cflow.srcaddr'] + ','+val['cflow.dstaddr']
                        value[pck['Frame'].split(':')[1]+"_"+flowno] = val
                        finalList.append(res_str)

    return finalList,value