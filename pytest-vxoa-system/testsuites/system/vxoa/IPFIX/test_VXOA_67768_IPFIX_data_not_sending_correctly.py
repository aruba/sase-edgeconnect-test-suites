import pytest
import logging

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import *

from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.generatetraffic import *
from session import *
from api.common.tShark import *
from templates.vxoa.xmlParse import *
import re
import pexpect
import os
import time
import ipaddress
import socket

pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.test_VXOA_67768_IPFIX_data_not_sending_correctly
]

class test_VXOA_67768_IPFIX_data_not_sending_correctly(FlowExport,TestCase):
    """
    VXOA-67768:  IPFIX data not sending correctly
    Feature: IPFIX
    Testbed: pvx100offshore12
    author: <redacted>
    Description: Verify there is no malformed flow due to long application group name
    Tests Covered:
    1. VRF enabled, Verify TCP packet information in flow details match with IPFIX receiver
    2. VRF enabled, Verify UDP packet information in flow details match with IPFIX receiver
    3. VRF enabled, Verify IP packet information in flow details match with IPFIX recevier
    4. Verify when Application Group name is very long, packet information in flow details match with IPFIX receiver, trigger multiple different Application Group packets to check field in every packet is ok.

    verify follwing fields for ICMP Traffic:
    protocol type,IP class of service,application name, destination IP
    source IP,packet count, ingress and egress interface


    """
    def init(self):
        pass

    def setUp(self):

        self.step = StepGenerator(self.__class__.__doc__)
        self.gms_rest = GmsRest()
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        self.step.genInfo("Get overlays")
        result = self.gms_rest.getApplyOverlays()

        if len(result) == 0:
            self.step.genInfo("creating default overlay and apply if there is no ov present")
            ol = {"name": "Testol",
                  "topology": {"topologyType": 1, "hubs": [], "useRegions": False, "externalHubs": []},
                  "match": {
                      "overlayAcl": "{\"data\":{\"Overlay_Testol\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                  "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}, "secondary": []},
                  "bondingPolicy": 2,
                  "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                     "localBreakout": {"primary": [], "backup": []}, "pathLoad": 1,
                                     "serviceLevelObjective": 1, "brownoutLossThreshold": 0,
                                     "brownoutLatencyThreshold": 0, "brownoutJitterThreshold": 0,
                                     "bandwidthThreshold": 80, "excludeBrownoutLinks": False}}
            id = self.gms_rest.addOverlay(ol)
            self.gms_rest.addApplyOverlays(overlayid=id)

        self.params = {}
        self.tcpTrafficType = ""

        self.init()

        self.sp_name = self.drive_data['sp_name']
        self.sps = []
        self.step.genInfo("Fetching the appliance from testbed")
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            self.step.genInfo( " *** *** *** ")
            self.step.genInfo ("%s" % self.sps[0])

        self.step.genInfo("creating session with appliance")
        self.spasession = ApplianceSession(self.sps[0])
        self.spbsession = ApplianceSession(self.sps[1])
        self.step.genInfo("creating -spsshell session with appliance")
        self.spsession_shell= Appliance_Shell(self.sps[0])

        self.step.genInfo("Fetching TGs from testbed")
        #self.tgs = createAllTgInfos()
        self.tgs = createSpecificTgInfos(["tga1", "tgb1"])

        self.step.genInfo("Fetching WANEM IPs from testbed")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wanIpeth1 = self.tb_para['WANEM_DPIP1']
        self.wanIpeth2 = self.tb_para['WANEM_DPIP2']
        self.ecva_lan0_ip = self.tb_para['vxa-lan0-ip']
        self.ecvb_lan0_ip = self.tb_para['vxb-lan0-ip']
        self.tga_eth1_ip = self.tb_para['tga1-eth1']
        self.tgb_eth1_ip = self.tb_para['tgb1-eth1']
        self.wanem_sess = {}
        ecvb_lan0_ip_full = self.ecvb_lan0_ip + '/24'
        self.ecvb_lan0_subnet = self.get_subnet(ecvb_lan0_ip_full)

        self.step.genInfo("tShark obj for initiating \ aborting tshark session on TG")
        self.tsharkobj = tshark(self.tgs[1]['tgsess'])

        self.step.genInfo("Fetching interface name and ID mapping")
        self.interface = self.getApplianceInterfaceDetails()

        self.step.genStep("Stop packet capture on collector[TGB]")
        self.stop_tshark()
        self.domain = "pinterest.com"
        self.url = "https://www.pinterest.com"
        self.domain_name = "www.pinterest.com"

    def test_VXOA_67768_IPFIX_data_not_sending_correctly(self):
        self.__enableSubnetSharingAndAddLocal()
        # self.init()
        self.vrf_init()
        self.enable_vrf()
        self.enableSubnetSharing_vrf(sps=self.sps)

        self.step.genInfo("Configure default route to eth1 on tga")
        self.tgs[0]['tgsess'].execute('ip route delete default')
        self.tgs[0]['tgsess'].execute('ip route add default via %s dev eth1'%self.ecva_lan0_ip)
        self.step.genInfo("Configure breakout on ecvb")
        self.spbsession.execute("enable")
        self.spbsession.execute("config terminal")
        self.spbsession.execute("subnet 0.0.0.0/0  segment Default nexthop %s interface lan0 metric 50"%self.tgb_eth1_ip)
        self.spbsession.execute("active-flows reset-all")
        self.spbsession.execute("write memory")
        self.spasession.execute("enable")
        self.spasession.execute("config terminal")
        self.spasession.execute("active-flows reset-all")
        self.spsession_shell.execute("ip route add %s/24 via %s  dev wan0"%(self.ecvb_lan0_subnet,self.wanIpeth1))
        self.step.genStep("Configure flow export on Appliance")
        self.config_flowExport(params=self.params,collector_ip=self.tgb_eth1_ip)
        #time.sleep(60)
        portFilter = '"port 2055"'
        self.start_tshark('eth1', portfilter=portFilter)
        time.sleep(120)
        self.step.genStep("TCP traffic, curl to domain %s"%self.domain)
        self.domain_ip_range = []
        for i in range(0,6):
            ip = self.__getIPbyDomainName(sess=self.tgs[0]['tgsess'], domain_name=self.domain)
            if ip in self.domain_ip_range:
                continue
            else:
                self.domain_ip_range.append(ip)

        self.domain_ip = self.__getIPbyDomainName(sess=self.tgs[0]['tgsess'], domain_name=self.domain_name)
        self.step.genInfo("Resolved IP address for domain %s is %s" % (self.domain, self.domain_ip))
        self.tgs[0]['tgsess'].execute("rm -f index.html")
        self.tgs[0]['tgsess'].execute('nohup curl %s &'%self.url, timeout=60)
        time.sleep(60)
        #self.tgs[0]['tgsess'].execute("rm -f index.html")
        #self.tgs[0]['tgsess'].execute('nohup curl %s &' % self.url, timeout=60)
        #time.sleep(30)
        self.flowdetails = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.domain_ip, '443', self.sps[0])

        '''
        flo src  dst  pckno	InI	opI	proto	octate	TOS	app_name	seq	
        1	tga	 tgb	1	 0	 7	  1	    176	    0	icmp	    2(Wan Tx)
        2	tgb	 tga	1	 7	 0	  1	    176	    0	icmp	    3(Wan Rx)
        3	tgb	 tga	1	 0	 5	  1	    84	    0	icmp	    4(Lan Tx)
        4	tga	 tgb	1	 5	 0	  1	    84	    0	icmp	    1(Lan rx)

        '''
        #Expected flows
        flowdetails = self.flowdetails

        RestFlowDict = [
            {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
             'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' (')[0],
             'cflow.tos': '0x00000000',
             'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
             'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
             #'cflow.packets': flowdetails['General']['Stats']['Outbound LAN pkts'],
             #'cflow.octets': flowdetails['General']['Stats']['Outbound LAN bytes'],
             #'cflow.outputint': '0',
             #'cflow.inputint': self.interface[flowdetails['General']['Route']['Ingress interface']],
             'cflow.flow_id': flowdetails['General']['Stats']['Flow ID'],
             'cflow.vrfname': flowdetails['General']['Segments']['Source Segment'].split(' (')[0]
             },
            {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
             'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' (')[0],
             'cflow.tos': '0x00000000',
             'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
             'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
             #'cflow.packets': flowdetails['General']['Stats']['Inbound LAN pkts'],
             #'cflow.octets': flowdetails['General']['Stats']['Inbound LAN bytes'],
             #'cflow.inputint': '0',
             #'cflow.outputint': self.interface[flowdetails['General']['Route']['Ingress interface']],
             'cflow.flow_id': flowdetails['General']['Stats']['Flow ID'],
             'cflow.vrfname': flowdetails['General']['Segments']['Dest Segment'].split(' (')[0]
             }
        ]

        self.step.genInfo("Waiting for flow to get exported")
        time.sleep(180)

        self.step.genStep("Stop packet capture on collector[TGB]")
        self.stop_tshark()

        self.step.genInfo("Convert pcap file to pdml")
        pdmlfile = self.tsharkobj.convertToXml()
        self.step.genInfo("SCP pdml file for analysis")
        self.scpfile_from_tg(pdmlfile, pdmlfile)

        with open(pdmlfile, 'r') as file:
            content = file.read()
        # Remove non-printable characters using regular expressions
        clean_content = re.sub(r'[^\x20-\x7E]', '', content)
        # Write the modified content back to the file
        with open(pdmlfile, 'w') as file:
            file.write(clean_content)

        temp_id = 'id=259'
        self.step.genInfo("Extract cflow info from pdml belongs to Template ID:[%s]" % (temp_id))

        flows, value, corrupted_flow = self.getFlows(pdmlfile, self.tgs[0]['datapath_ip'], self.domain_ip, temp_id)
        if corrupted_flow:
            self.step.genInfo("Malformed flow packet detected")
        self.mergeflows(list(value.values()))
        self.step.genInfo("actual flows %s" % (list(value.values())))
        flowMatch = self.compareflows(RestFlowDict, list(value.values()))

        assert_true(flowMatch)
        if flowMatch:
            self.step.genStep("Pass: ALl CFLOWS exported successfully")
        os.remove(pdmlfile)
        assert_false(corrupted_flow)


    def config_flowExport(self, collector_ip='',params={}):
        self.step.genStep("Configure Flow Export")
        netF1 = {}
        if params == {}:
            netF1 = {
                "active_timeout": 1,
                "collector_type1": "ipfix-udp",
                "collector_type2": "ipfix-udp",
                "if_wan_tx": True,
                "enable": True,
                "ipaddr1": collector_ip ,  # hardcoded
                "if_lan_rx": True,
                "ipaddr2": "0.0.0.0",
                "if_lan_tx": True,
                "if_wan_rx": True,
                "ipfix_tmplt_rfrsh_t": 1,
                "port1": 2055,
                "port2": 2055,
                "optional_ies": {"app_perf_ies": True, "zbf_ies": True}
            }

        netF1.update(params)
        appliancePostBySp(RestURL.NETFLOW, netF1, self.sps[0])

    def __getIPbyDomainName(self, sess, domain_name=""):
        ipPattern = re.compile('\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}')
        if re.match(ipPattern, domain_name):
            return domain_name
        else:
            output = sess.execute("ping %s -c 3" % domain_name)
            ret = re.findall(ipPattern, output)
            if len(ret) > 0:
                return ret[0]
            else:
                return domain_name

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        import ipaddress

        flows = applianceGetBySp(RestURL.FLOWS_S2, sp)['flows']
        self.step.genInfo(flows)
        src_ip = ipaddress.ip_address(src_ip)
        dst_ip = ipaddress.ip_address(dst_ip)

        flow = \
            [x for x in flows if port in [str(x[10]), str(x[17])] and src_ip == ipaddress.ip_address(x[9]) and ((x[16] in self.domain_ip_range) or (dst_ip == ipaddress.ip_address(x[16])))][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        self.step.genInfo(raw_info)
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
        self.step.genInfo("Flow Detail Rest info: %s" % flows)
        return details

    def getFlows(self,xmlFile, srcIp, dstIp, temp_id='id=259'):
        '''
        get cflow for given scrIp/dstIP
        :param xmlFile:
        :param srcIp:
        :param dstIp:
        :return:
        '''
        pktList = getflowFromXml(xmlFile)
        value = {}
        finalList = []
        corrupted_flow = False
        self.step.genInfo('Get the flow with srcIP %s and dstIp %s'%(srcIp,dstIp))
        for pck in pktList:
            if temp_id not in pck['Set']:
                continue
            for flowno, val in list(pck['Set'][temp_id].items()):
                self.step.genInfo("flow with temp id %s is:"%temp_id)
                self.step.genInfo("%s" %val)
                if 'cflow.srcaddr' in list(val.keys()):
                    if ((val['cflow.srcaddr'] == srcIp) and ((val['cflow.dstaddr'] in self.domain_ip_range) or val['cflow.dstaddr']== dstIp)) or (
                            ((val['cflow.srcaddr'] in self.domain_ip_range) or val['cflow.srcaddr'] == dstIp) and (val['cflow.dstaddr'] == srcIp)):
                        if (val['cflow.packets'] != '0'):
                            res_str = '' + pck['Frame'] + ',' + flowno + ',' + val['cflow.srcaddr'] + ',' + val[
                                'cflow.dstaddr']
                            value[pck['Frame'].split(':')[1] + "_" + flowno] = val
                            finalList.append(res_str)
                    if float(val['cflow.timedelta']) > 0:
                        self.step.genInfo("No anamolies seen in the flow")
                    else:
                        self.step.genStep("Malformed packet seen")
                        self.step.genInfo(val)
                        corrupted_flow = True

        return finalList, value, corrupted_flow

    def get_subnet(self,ip_address):
        ip_network = ipaddress.IPv4Network(ip_address, strict=False)
        subnet = ip_network.network_address
        return str(subnet)

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b']
        list([appliancePostByIndex(RestURL.SYSTEM, subents, x) for x in self.indexes])

    def tearDown(self):
        self.step.genInfo("Start Teardown")
        self.tgs[0]['tgsess'].execute('ip route delete default')
        mgmt_addr = copy.deepcopy(self.tgs[0]['mgmt_addr'])
        mgmt_gateway = self.replace_last_octet_with_1(mgmt_addr)
        self.tgs[0]['tgsess'].execute('ip route add default via %s dev eth0'%mgmt_gateway)
        self.step.genInfo("Unconfigure breakout on ecvb")
        self.spbsession.execute("enable")
        self.spbsession.execute("config terminal")
        self.spbsession.execute(
            "no subnet 0.0.0.0/0  segment Default nexthop %s interface lan0" % self.tgb_eth1_ip)
        self.spbsession.execute("write memory")
        self.spsession_shell.execute("ip route del %s/24 via %s  dev wan0" % (self.ecvb_lan0_subnet, self.wanIpeth1))
        self.remove_netFlow_SP1()

    def scpfile_from_tg(self,filename , path):
        command = "scp -r "  + self.tgs[1]['login'] + "@" + self.tgs[1]['mgmt_addr'] + ":" + path + " " + filename
        child = pexpect.spawn(command,timeout=180)
        self.step.genInfo('cmd %s' %(command))
        i = child.expect(['assword', r"yes/no"], timeout=None)
        if i == 0:
            child.sendline(self.tgs[1]['password'])
        elif i == 1:
            child.sendline("yes")
            child.expect("assword:", timeout=60)
            child.sendline(self.tgs[1]['password'])
        data = child.read()
        child.close()

    def replace_last_octet_with_1(self,ip_address):
        try:
            ip = ipaddress.IPv4Address(ip_address)
            new_ip = str(ipaddress.IPv4Address(int(ip) & 0xFFFFFF00 | 0x00000001))
            return new_ip
        except ipaddress.AddressValueError:
            return None

    def get_destination_ip(self,domain):
        try:
            ip_address = socket.gethostbyname(domain)
            return ip_address
        except socket.gaierror:
            return None

    def reverse_dns_lookup(self,ip_address):
        try:
            hostname = socket.gethostbyaddr(ip_address)[0]
            return hostname
        except socket.herror:
            return None

    def compareflows(self,expectedFlowDict,ActualFlowDict):
        isflowexisted = True
        self.step.genInfo('Compare actual flow with expected flow')
        for i in expectedFlowDict:
            for j in ActualFlowDict:
                if self.issubset(j,i):
                    self.step.genStep("Expected flow matches with Actual flow")
                    ActualFlowDict.remove(j)
                    break
            else:
                isflowexisted = False
                self.step.genStep("FAIL: Expected flow %s doesnt matches with any of Actual flow %s" % (i , j))
            return isflowexisted
