'''
Created on 11/04/2020

@author: <redacted-email>
'''

import random
from generatetraffic import *
import logging

logger = logging.getLogger(__name__)

class tshark():
    '''
    lib assumes the tshark package is already installed on m/c
    Start/Stop tshark
    conevert pcap to json/pdml
    '''

    def __init__(self,session):
        self.pcap = 'p'+ str(random.randint(100,1000))+'.pcap'
        logger.info('pcap file created %s'%self.pcap)
        self.session = session

    def startTshark(self,intf):
        logger.info("Kill all existing tShark processes")
        self.session.execute("killall -9 tshark")
        self.session.execute("cd /tmp")
        self.session.execute("rm -f *.pcap")
        self.session.execute("rm -rf *.pdml")
        self.session.execute("cd ..")
        time.sleep(20)
        try:
            self.session.execute("tshark -nn -i %s -w /tmp/%s &" %(intf,self.pcap))
            out = self.session.execute("ps -eaf | grep tshark")
            if 'tshark -nn' in out:
                logger.info("tShark started sucssefully.Check pcap file%s" %(self.pcap))
                logger.debug(out)
            else:
                logger.error("Could not start tShark")
        except:
            logger.exception("Exception occured while starting tShark")


    def startTsharkWithProtoFilter(self,intf,portfilter):
        logger.info("Kill all existing tShark processes")
        self.session.execute("killall -9 tshark")
        self.session.execute("cd /tmp")
        self.session.execute("rm -f *.pcap")
        self.session.execute("rm -rf *.pdml")
        self.session.execute("rm -rf *.json")
        self.session.execute("cd ..")
        try:
            self.session.execute("tshark -nn -i %s -f %s -w /tmp/%s &" %(intf,portfilter,self.pcap))
            out = self.session.execute("ps -eaf | grep tshark")
            if 'tshark -nn' in out:
                logger.info("tShark started sucssefully.Check pcap file%s" %(self.pcap))
                logger.debug(out)
            else:
                logger.error("Could not start tShark")
        except:
            logger.exception("Exception occured while starting tShark")


    def abortTshark(self):
        logger.info("Kill all existing tShark processes")
        self.session.execute("killall -9 tshark")

    def convertToXml(self):
        #Use /bin/bash -c when command has pipe(|) or redirects (>)
        #pexpect doesnt interpret Meta chars (| > etc) for that we need to start shell
        self.session.execute('/bin/bash -c "tshark -r /tmp/%s -T pdml > /tmp/%s.pdml"' %(self.pcap,(self.pcap).split('.')[0]))
        logger.info("pcap %s sucssefully converted into %s.pdml" % (self.pcap,(self.pcap).split('.')[0]))
        return '/tmp/' + self.pcap.split('.')[0] + '.pdml'

    def convertToJson(self):
        #Use /bin/bash -c when command has pipe(|) or redirects (>)
        #pexpect doesnt interpret Meta chars (| > etc) for that we need to start shell
        self.session.execute('/bin/bash -c  "tshark -r /tmp/%s -T json > /tmp/%s.json"' %(self.pcap,(self.pcap).split('.')[0]))
        logger.info("pcap %s sucssefully converted into %s.json" % (self.pcap,(self.pcap).split('.')[0]))
        return '/tmp/' + self.pcap.split('.')[0] + '.json'


