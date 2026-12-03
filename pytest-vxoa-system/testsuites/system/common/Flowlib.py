from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.appliancerestsession import *
from api.common.vmwaretools import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.system_helpers import *
from conftest import assert_equal
import pdb
import re
import pprint
import time


class Flowlib(object):
    def __init__(self):
        self.step = StepGenerator(self.__class__.__doc__)
        #self.sphandle=sphandle
        #self.spsessions = map(lambda x: ApplianceSession(x), self.sps)
        #self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.sp1=OSPF_SP_lib(self.spsessions[0], self.sps)
        #self.sp2=OSPF_SP_lib(self.spsessions[1], self.sps)
        #self.gmsrest = GmsRest()
        #self.tb = GmsTestGlobals.getTestbed().name        
        #self.gmsrest = GmsRest()
        #self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

    def get_latest_flow(self, appNum, ip1, ip2, protl):
        #self.step.genInfo(self.flows)
        #for x in self.ospfc:
        #    self.sphandle.execute(x)
        #for x in self.flows:
        #    self.step.genInfo(x)
        #    self.step.genInfo(" ======================================================= ")
        self.flowHelp = FlowsHelpers()
        if appNum == 1:
            self.flows = self.flowHelp.getFlows()
        else:
            self.flows = self.flowHelp.getFlows(other_app='yes')          
        self.allFID = []

        self.new1 = [x for x in self.flows if x[9] == ip1 and x[16] == ip2 and x[26] == protl]
        t1 = len(self.new1)
        self.step.genInfo ("Total for self.new1 : %s" % t1)
        #for y in self.new1:        
        #    self.step.genInfo(y)
        #    self.step.genInfo(" ****************************************************  ")
        for x in self.new1:
            self.allFID.append(x[0])

        #self.step.genInfo("Here is self.allFID: %s" % self.allFID)
        self.allFID_int = []
        for a in self.allFID:
            self.allFID_int.append(int(a))

        #self.step.genInfo("Here is self.allFID_int: %s" % self.allFID_int)    
        getmax = max(self.allFID_int)
        self.step.genInfo("THE MAX flow id : %s" % getmax)
        self.latestFlow = [x for x in self.new1 if x[0] == str(getmax)]
        self.step.genInfo(" ===================================================== ")
        self.step.genInfo("THE LATEST FLOW: %s" % self.latestFlow)
        return getmax, self.latestFlow

    def latest_FlowID_rest(self, ip1, ip2, app=1):
        if app == 1:
            what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2))
        else:
            what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2), other_app="yes")        
        self.step.genInfo(json.dumps(what1, indent=4))
        getall = []
        for x in what1['flows']:
            self.step.genInfo(x)
            self.step.genInfo(" +++++++++++++++++++++++++++++++++ ")
            getall.append(x[0])
        #for x in what1['flows']: getall.append(int(x['flows'][0]))   
        self.step.genInfo(getall)
        max1 = max(getall)
        self.step.genInfo("The latest flow id: %s" % max1)
        for x in what1['flows']:
            if x[0] == max1:
                seq1 = x[1]
                self.step.genInfo(" The sequence: %s" % seq1)
                return max1, seq1 
        #detailInfo = applianceGet(RestURL.FLOW_DETAILS2 % (max1, seq1))
        #self.step.genInfo(json.dumps(detailInfo, indent = 4))


    def latest_FlowID_rest_1_93(self, ip1, ip2, x):
        #if app == 1:
        #    what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2))
        #else:
        #    what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2), other_app="yes")
        what1 = applianceGetBySp(RestURL.FLOWS_S1_93 % (ip1, ip2), x)

        self.step.genInfo(json.dumps(what1, indent=4))
        getall = []
        for x in what1['flows']:
            self.step.genInfo(x)
            self.step.genInfo(" +++++++++++++++++++++++++++++++++ ")
            getall.append(x[0])
        #for x in what1['flows']: getall.append(int(x['flows'][0]))
        self.step.genInfo(getall)
        max1 = max(getall)
        self.step.genInfo("The latest flow id: %s" % max1)
        for x in what1['flows']:
            if x[0] == max1:
                seq1 = x[1]
                self.step.genInfo(" The sequence: %s" % seq1)
                return max1, seq1
        #detailInfo = applianceGet(RestURL.FLOW_DETAILS2 % (max1, seq1))
        #self.step.genInfo(json.dumps(detailInfo, indent = 4))



    def latest_FlowID_rest_1(self, ip1, ip2, x):
        #if app == 1:
            #what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2))

        what1 = applianceGetBySp(RestURL.FLOWS_S1 % (ip1, ip2), x)
        #else:
        #    what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2), other_app="yes")

        self.step.genInfo(json.dumps(what1, indent=4))
        getall = []
        for x in what1['flows']:
            self.step.genInfo(x)
            self.step.genInfo(" +++++++++++++++++++++++++++++++++ ")
            getall.append(x[0])
        #for x in what1['flows']: getall.append(int(x['flows'][0]))
        self.step.genInfo(getall)
        max1 = max(getall)
        self.step.genInfo("The latest flow id: %s" % max1)
        for x in what1['flows']:
            if x[0] == max1:
                seq1 = x[1]
                self.step.genInfo(" The sequence: %s" % seq1)
                return max1, seq1


    def latest_FlowID_rest_3(self, ip1, ip2, x):
        #if app == 1:
            #what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2))

        what1 = applianceGetBySp(RestURL.FLOWS_S3 % (ip1, ip2), x)
        #else:
        #    what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2), other_app="yes")
        self.step.genInfo(" * * * * * FOLLOWING WHAT1 STARTS * * * * * ")
        self.step.genInfo(json.dumps(what1, indent=4))
        self.step.genInfo(" * * * * * FOLLOWING WHAT1 ENDS * * * * * ")
        getall = []
        for x in what1['flows']:
            self.step.genInfo(x)
            self.step.genInfo(" +++++++++++++++++++++++++++++++++ ")
            getall.append(x[0])
        #for x in what1['flows']: getall.append(int(x['flows'][0]))
        self.step.genInfo(" ***** FOLLOWING getall Starts *****")
        self.step.genInfo(getall)
        self.step.genInfo(" ***** FOLLOWING getall END *****")
        max1 = max(getall)
        self.step.genInfo("The latest flow id: %s" % max1)
        for x in what1['flows']:
            if x[0] == max1:
                seq1 = x[1]
                self.step.genInfo(" The sequence: %s" % seq1)
                return max1, seq1


    def latest_FlowID_rest_4(self, ip1, ip2, x):
        #if app == 1:
            #what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2))

        what1 = applianceGetBySp(RestURL.FLOWS_S4 % (ip1, ip2), x)
        #else:
        #    what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2), other_app="yes")
        self.step.genInfo(" * * * * * FOLLOWING WHAT1 STARTS * * * * * ")
        self.step.genInfo(json.dumps(what1, indent=4))
        self.step.genInfo(" * * * * * FOLLOWING WHAT1 ENDS * * * * * ")
        getall = []
        for x in what1['flows']:
            self.step.genInfo(x)
            self.step.genInfo(" +++++++++++++++++++++++++++++++++ ")
            getall.append(x[0])
        #for x in what1['flows']: getall.append(int(x['flows'][0]))
        self.step.genInfo(" ***** FOLLOWING getall Starts *****")
        self.step.genInfo(getall)
        self.step.genInfo(" ***** FOLLOWING getall END *****")
        max1 = max(getall)
        self.step.genInfo("The latest flow id: %s" % max1)
        for x in what1['flows']:
            if x[0] == max1:
                seq1 = x[1]
                self.step.genInfo(" The sequence: %s" % seq1)
                return max1, seq1


    def find_no_flow(self, ip1, ip2, x):

        what1 = applianceGetBySp(RestURL.FLOWS_S4 % (ip1, ip2), x)
        #else:
        #    what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2), other_app="yes")
        self.step.genInfo(" * * * * * FOLLOWING WHAT1 STARTS * * * * * ")
        self.step.genInfo(json.dumps(what1, indent=4))
        self.step.genInfo(" * * * * * FOLLOWING WHAT1 ENDS * * * * * ")
        getall = []
        for x in what1['flows']:
            self.step.genInfo(x)
            self.step.genInfo(" +++++++++++++++++++++++++++++++++ ")
            getall.append(x[0])
        #for x in what1['flows']: getall.append(int(x['flows'][0]))
        self.step.genInfo(" ***** FOLLOWING getall Starts *****")
        self.step.genInfo(getall)
        self.step.genInfo(" ***** FOLLOWING getall END *****")
        getall_long = len(getall)
        if len(getall) == 0:
            self.step.genInfo(" NOT find flow - source %s, dest %s" % (self.tg2_ipa, self.tg1_ipa))
        else:
            self.step.genInfo(" Found flow - source %s, dest %s" % (self.tg2_ipa, self.tg1_ipa))
        return getall_long 




    def latestFlow_details(self, max1, seq1, app=1):
        if app == 1:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (max1, seq1))
        else:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (max1, seq1), other_app="yes")
        self.step.genInfo(json.dumps(raw_info, indent=4))
        details = {}
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo(json.dumps(details, indent = 4))
        return details

    def latestFlow_details_1(self, max1, seq1, x):
        #if app == 1:
        #raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (max1, seq1))
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (max1, seq1), x)
        #else:
        #    raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (max1, seq1), other_app="yes")
        self.step.genInfo(json.dumps(raw_info, indent=4))
        details = {}
        for info in raw_info:
            for tab in info.keys():
                tab = str(tab).strip()
                details[tab] = {}
                for sec in info[tab].keys():
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in dtl.keys():
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo(json.dumps(details, indent = 4))
        return details



    def flow_details_by_SP(self, idnum, seqnum, apph, spip):
        raw_info = self.__applianceGet(RestURL.FLOW_DETAILS2 % (idnum, seqnum), apph, spip)
        #self.step.genInfo(json.dumps(raw_info, indent=4))
        details = {}
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        #self.step.genInfo(json.dumps(details, indent = 4))
        return details        

    def latest_FlowID_by_SP(self, tailURL, apph, spip):
        what1 = self.__applianceGet(tailURL, apph, spip)
        #what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2), apph)       
        self.step.genInfo(json.dumps(what1, indent=4))
        getall = []
        for x in what1['flows']:
            self.step.genInfo(x)
            self.step.genInfo(" +++++++++++++++++++++++++++++++++ ")
            getall.append(x[0])
        #for x in what1['flows']: getall.append(int(x['flows'][0]))   
        self.step.genInfo(getall)
        if len(getall) == 0:
            self.step.genInfo(" Can not find the latest flow by your requirement. ")
            max1 = seq1 = -1
            return max1, seq1
        max1 = max(getall)
        self.step.genInfo("The latest flow id: %s" % max1)
        for x in what1['flows']:
            if x[0] == max1:
                seq1 = x[1]
                self.step.genInfo(" The sequence: %s" % seq1)
                return max1, seq1     

    def latest_Flow_id_seq_by_url(self, url, app=1):
        if app == 1:
            what1 = applianceGet(url)
        else:
            what1 = applianceGet(url, other_app="yes")
        self.step.genInfo(json.dumps(what1, indent=4))
        getall = []
        for x in what1['flows']:
            self.step.genInfo(x)
            self.step.genInfo(" +++++++++++++++++++++++++++++++++ ")
            getall.append(x[0])
        self.step.genInfo(getall)
        max1 = max(getall)
        self.step.genInfo("The latest flow id: %s" % max1)
        for x in what1['flows']:
            if x[0] == max1:
                seq1 = x[1]
                self.step.genInfo(" The sequence: %s" % seq1)
                return max1, seq1

    def BGP_configPage_by_SP(self, tailURL, apph, spip):
        what1 = self.__applianceGet(tailURL, apph, spip)
        #what1=applianceGet(RestURL.FLOWS_S1 % (ip1, ip2), apph)
        self.step.genInfo(json.dumps(what1, indent=4))
        return what1
        '''
        getall = []
        for x in what1['flows']:
            self.step.genInfo(x)
            self.step.genInfo(" +++++++++++++++++++++++++++++++++ ")
            getall.append(x[0])
        #for x in what1['flows']: getall.append(int(x['flows'][0]))
        self.step.genInfo(getall)
        max1 = max(getall)
        self.step.genInfo("The latest flow id: %s" % max1)
        for x in what1['flows']:
            if x[0] == max1:
                seq1 = x[1]
                self.step.genInfo(" The sequence: %s" % seq1)
                return max1, seq1
        '''

    def __applianceGet(self, tail_url, sp, spip):
        cookie = getApplianceRestSession(sp)
        # url = 'https://'+sp['mgmt_addr']+'/rest/json/' + tail_url
        url = 'https://'+spip+'/rest/json/' + tail_url
        logger.info("Get data from Appliance Rest. URL:%s. Cookie:%s." % (url, cookie))
        request = urllib.request.Request(url)
        request.add_header('Cookie', cookie)
        if 'edgeosCsrfToken' in cookie:
            x_xsrf_token = re.findall(r'edgeosCsrfToken=(.*?);', cookie)[0]
            request.add_header('X-XSRF-Token', x_xsrf_token)
        response = urllib.request.urlopen(request)
        closeApplianceSession(sp, cookie)
        json_resp = json.loads(response.read())
        return json_resp

    def NextHopSelf_configNeighbor_by_SP(self, tailURL, apph, spip):
        whname = self.__applianceGet(tailURL, apph, spip)
        self.step.genInfo(json.dumps(whname, indent=4))
        return whname    

    def AD_configPage_by_SP(self, tailURL, apph, spip):
        whname = self.__applianceGet(tailURL, apph, spip)
        self.step.genInfo(json.dumps(whname, indent=4))
        return whname            
