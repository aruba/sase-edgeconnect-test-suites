from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from urllib.error import HTTPError
import copy
import re
import time


class SystemVxoaAVCAttributesTemp(SystemVxoaTemp, FlowsHelpers):
    """
    AVC Attributes
    Author:Jkumar
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.src_tg_name = self.drive_data['tgs_name'][0]
        self.src_tg_eth1_ip = self.drive_data['tga_eth1_ip'][0]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.allspsessions = []
        self.spsession = {}
        self.gmsrest = GmsRest()
        self.sps = ApMgmGlobals.getallAppliance()
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.netpk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.iptoint = lambda x: sum(
            [256 ** j * int(i) for j, i in enumerate(x.split('.')[::-1])])

    def ping_application(
            self,
            src_tgs_name=None,
            src_tg_ip=None,
            application_ip=None):
        if (src_tg_ip is None) or (application_ip is None):
            self.step.genStep("Provide Source TG IP and application_ip ")
        else:
            tgs_name = [src_tgs_name]
            tgs = createSpecificTgInfos(tgs_name, 'full')
            self.traffic_src_sess = tgs[0]['tgsess']
            self.step.genInfo(
                "Send ping traffic, src: %s, dst: %s." %
                (src_tg_ip, application_ip))
            self.traffic_src_sess.execute("nohup ping %s &" % (application_ip))

    def udp_traffic_to_ip(
            self,
            src_tgs_name=None,
            src_tg_ip=None,
            application_ip=None):
        if (src_tg_ip is None) or (application_ip is None):
            self.step.genStep("Provide Source TG IP and application_ip ")
        else:
            tgs_name = [src_tgs_name]
            tgs = createSpecificTgInfos(tgs_name, 'full')
            self.traffic_src_sess = tgs[0]['tgsess']
            self.step.genInfo(
                "Send UDP traffic, src: %s, dst: %s." %
                (src_tg_ip, application_ip))
            self.traffic_src_sess.execute("nohup iperf -c %s -u &" % (application_ip))

    def verifyFlowDetail(
            self,
            netpk=None,
            src=None,
            dst=None,
            protocol=None,
            multiple_details=False,
            expected_flow_details=None,
            uptime=None,
            section='General',
            sub_section=None,
            flow_field=None,
            value=None):
        """
                Verify flow detail for specific flows
                if multiple_details is True, user has to provide details in following format (example)
                expected_flow_details = [
                                        {'section' : 'General',
                                         'sub_section' : 'Segments',
                                         'flow_field' : 'Source Segment',
                                         'value' : 'red'
                                        },
                                        {'section' : 'NAT',
                                         'sub_section' : 'LAN SNAT',
                                         'flow_field' : 'NAT IP',
                                         'value' : '<redacted-ip>'
                                        }]
        """
        self.step.genStep("Fetching Flow with src and dst ip")
        if uptime is None:
            uptime = "last5m%7Cterm5m"
        if src and dst:
            self.url = "flow?nePk=" + netpk + "&&ip1=" + src + "&&&ip2=" + dst + "&&&ipEitherFlag=true&portEitherFlag=true&&&&&&protocol=" + \
                protocol + "&&dscp=any&&&&&&&filter=all&edgeHA=false&builtIn=false&uptime=" + uptime + "&bytes=total&duration=any&"
        self.step.genStep(self.url)
        self.af1 = getGmsRestSession(self.url)
        self.step.genInfo(self.af1)
        fl_lst = [x for x in self.af1["flows"] if src and dst in x]
        self.step.genInfo(fl_lst)
        if len(fl_lst) >= 1:
            for i in fl_lst:
                if dst in i:
                    id = i[0]
                    seq = i[1]
                    break
                else:
                    return False
            self.getflowurl = "flow/flowDetails2?nePk=" + netpk + \
                "&id=" + str(id) + "&seq=" + str(seq)
            flow_detail_list = getGmsRestSession(self.getflowurl)
            self.step.genInfo(flow_detail_list)
            flow_detail = {}
            for i in flow_detail_list:
                flow_detail.update(i)
            self.step.genInfo(
                "expected_flow_details %s " %
                expected_flow_details)
            if multiple_details:
                assert expected_flow_details is not None, "A list of flow details(dictionary) expected"
                for details in expected_flow_details:
                    self.found = False
                    try:
                        act_details = flow_detail[details['section']]
                        act1_details = act_details[details['sub_section']]
                        for i in act1_details:
                            if str(
                                details['value']) in str(
                                i.get(
                                    details['flow_field'])):
                                self.step.genInfo(
                                    "Required flow Detail for specific flow found")
                                self.step.genInfo(
                                    "Actual Value-> %s : Expected-> %s" %
                                    (i.get(
                                        details['flow_field']),
                                        details['value']))
                                self.found = True
                                break
                        if not(self.found):
                            self.step.genInfo(
                                "Following flow Detail for specific flow not found")
                            self.step.genInfo(str(details))
                            #self.step.genInfo("The found value is %s" % str(act_details[details['sub_section']][details['flow_field']]))
                            return False
                    except KeyError as e:
                        self.step.genInfo(
                            "Following flow Detail for specific flow not found")
                        self.step.genInfo(str(details))
                        self.step.genInfo(e)
                        return False
                return True
            else:
                assert sub_section is not None, "Please provide valid sub_section"
                assert flow_field is not None, "Please provide valid flow_field"
                assert value is not None, "Please provide valid value to be verified"
                act_details = flow_detail[section]
                if act_details[sub_section][flow_field] == value:
                    self.step.genInfo(
                        "Required flow Detail for specific flow found")
                    return True
                else:
                    self.step.genInfo(
                        "Required flow Detail for specific flow not found")
                    return False
        else:
            self.step.genInfo("Flow not found")
            return False

    def abortTraffic(self):
        """
        Abort all traffic
        """
        self.step.genStep("Aborting AVC traffic")
        self.traffic_src_sess.execute("killall ping")
        self.traffic_src_sess.close()
        self.step.genInfo("Traffic aborted")

    def createAddressMap(self):
        self.step.genStep(
            "Add the new application definition with type Address Map.")
        postGmsRestSession(
            GmsRestURL.APP_DEFINITION_ADDRESS_MAP_POST %
            (self.iptoint(
                self.ip_start), self.iptoint(
                self.ip_end)), self.ipIntelligenceConfig)

    def deleteAppDefinition(self):
        self.step.genStep("Delete the new application definition on GMS.")
        deleteGmsRestSession(
            GmsRestURL.APP_DEFINITION_ADDRESS_MAP_POST %
            (self.iptoint(
                self.ip_start), self.iptoint(
                self.ip_end)))

    def synchronizeApplianceConfiguration(self):
        self.step.genStep("synchronize ecva on gms.")
        postGmsRestSession(GmsRestURL.APPLIANCE_RESYNC, { "nePks": [str(self.netpk1)]})

    def find_in_avc_data(self,tail_url=None):
        if tail_url:
            return getGmsRestSession(tail_url)
