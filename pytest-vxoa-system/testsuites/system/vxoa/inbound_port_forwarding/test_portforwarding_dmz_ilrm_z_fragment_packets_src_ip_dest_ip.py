import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline,
    pytest.mark.test_portforwarding_dmz_ilrm_z_fragment_packets_src_ip_dest_ip,
    pytest.mark.skip()
]
class TestPortForwardingDMZILRMFragmentPacketsSrcIPDestIP(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-45426 - Verify DMZ with Fragmented packets.
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.system_mod = 'inline'
        self.zones = ['test']
        self.spb_wan1 = self.tb_para['SP4_APPIP']

    def before(self):
        # system mode: bridge, inline
        sys_info = getSystemInfo(self.spsessions[self.sps_num])
        if self.system_mod not in sys_info['System Mode']:
            self.changeApplianceMode(sps_num=self.sps_num, tgsession=self.tgsession, dest_mode=self.system_mod)
        else:
            self.configureTG()
        # self.tg_ip is set after config TG
        self.tg_ip = self.tgsession.execute(
            "ip addr show eth2 |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'")
        self.port_configuration = [
            {
                "srcSubnet": "%s/32" % self.wanem_ip,
                "destSubnet": "%s/32" % self.tg_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]
        self.security_action = 'Allow'
        self.security_reason = 'Implicit Policy'
        self.security_ingress_zone = 'Default (0)'
        self.security_egress_zone = 'Default (0)'

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        '''
            1. Configure DMZ with source IP as wan client IP and destination IP as lan server IP.
            2. Send fragmented packets from client to server and verify.
            3. Change the FW mode to Stateful + SNAT
            4. Send fragmented packets from client to server and verify.
        '''
        self.before()
        self.configure_security_mode(sps_num=self.sps_num)
        self.step.genStep("Configure the Inbound Port Forwarding Rules to forward %s traffic to port %d on tgb" % (
            self.prot, self.port))
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration)
        self.sendTraffic()
        self.verifySpoofingFlowDetail()
        self.abortTraffic()
        self.security_mode = self.security_modes[2]
        self.configure_security_mode(sps_num=self.sps_num)
        self.sendTraffic()
        self.verifySpoofingFlowDetail()

        self.after()

    def verifySpoofingFlowDetail(self):
        self.step.genStep("Get matched spoofing flows.")
        for i in range(10):
            self.verifyFlowsCount(expected=None, ports=None, protocol=self.prot)
            if len(self.flows) >= 1:
                port = [self.flows[0][17]]
                break
            time.sleep(10)
        self.step.genStep("Verify flow details are correct.")
        act_details = self.getFlowDetailRest(port)['General']

        self.step.genInfo(
            "Security-Action, act: %s, exp: %s." % (act_details['Security']['Action'], self.security_action))
        assert_equal(act_details['Security']['Action'], self.security_action)
        self.step.genInfo(
            "Security-Reason, act: %s, exp: %s." % (act_details['Security']['Reason'], self.security_reason))
        assert_equal(act_details['Security']['Reason'], self.security_reason)
        self.step.genInfo("Security-Dest Zone, act: %s, exp: %s." % (
            act_details['Security']['Dest Zone'], self.security_egress_zone))
        assert_equal(act_details['Security']['Dest Zone'], self.security_egress_zone)
        self.step.genInfo("Security-Source Zone, act: %s, exp: %s." % (
            act_details['Security']['Source Zone'], self.security_ingress_zone))
        assert_equal(act_details['Security']['Source Zone'], self.security_ingress_zone)

    def verifyFlowsCount(self, expected, loops=10, interval=10, ports=['0'], protocol=None):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        """
        self.step.genStep("Verify %s flows are generated(src: %s, dst:%s, ports: %s, protocol: %s)." % (expected, self.wanem_ip, self.tg_ip, ports, protocol))
        for i in range(loops):
            flows_rest = applianceGetByIndex(RestURL.FLOWS, 'b')['flows']
            self.step.genInfo(flows_rest)
            self.flows = []
            if ports == None:
                self.flows += [x for x in flows_rest if sorted([self.wanem_ip, self.tg_ip]) == sorted([x[9], x[16]])]
            else:
                for port in ports:
                    self.flows += [x for x in flows_rest if port in [str(x[10]), str(x[17])] and sorted([self.wanem_ip, self.tg_ip]) == sorted([x[9], x[16]])]
            if protocol != None:
                self.flows = [x for x in self.flows if protocol == x[26]]
            if expected == None:
                return True
            if len(self.flows) == expected:
                return True
            logging.info("---------Loop %s: %s." % (i+1,self.flows))
            time.sleep(interval)
        return False

    def getFlowDetailRest(self, port, index=0):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (self.wanem_ip, self.tg_ip, port))
        flow = sorted(self.flows, key=lambda x: x[0])[index]
        details = {}
        raw_info = applianceGetByIndex(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), 'b')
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
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def sendTraffic(self):
        self.step.genStep("Generate tcp flow with spoofing ip as source ip: src: %s, dst: %s." % (self.wanem_ip, self.tg_ip))
        self.wanemsession.execute("nohup nmap -S %s -e eth1 -sS %s -p%s -PN &" % (self.wanem_ip, self.tg_ip, "1-100"))

    def abortTraffic(self):
        self.step.genStep("killall -9 nmap, reset flows.")
        self.wanemsession.execute("killall -9 nmap")
        self.tgsession.execute('killall -9 nmap')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        time.sleep(5)

    def tearDown_Case(self):
        self.step.genStep("Tear down test case")
        self.abortTraffic()

    def test_portforwarding_dmz_ilrm_z_fragment_packets_src_ip_dest_ip(self):
        self.systemInboundPortForwardingDMZTemp()
