import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline,
    pytest.mark.test_portforwarding_dmz_ilrm_icmp_src_ip_dest_ip
]
class TestPortForwardingDMZILRMICMPSrcIPDestIP(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-45431 - Verify DMZ with ICMP, GRE traffic.
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.system_mod = 'inline'
        self.zones = ['test']
        self.spb_wan1 = self.tb_para['SP4_APPIP']
        self.flowscli = FlowsCli()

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
        self.security_ingress_zone = 'default'
        self.security_egress_zone = 'default'
        self.ips = [self.wanem_ip, self.tg_ip]

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        '''
            1. Configure MTU on server, SPB and client, and configure DMZ with source IP as wan client IP and destination IP as lan server IP.
            2. Send jumbo frames from client to server and verify.
            3. Change the FW mode to Stateful + SNAT
            4. Send fragmented packets from client to server and verify.
        '''
        self.before()
        self.configure_security_mode(sps_num=self.sps_num)
        self.step.genStep("Configure the Inbound Port Forwarding Rules to forward %s traffic to port %d on tgb" % (
            self.prot, self.port))
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration)
        self.wanemsession.execute("ping -s 8972 %s > /dev/null &" % self.tg_ip)

        self.verifyIcmpFlowDetail()
        self.wanemsession.execute("killall -9 ping")
        self.security_mode = self.security_modes[2]
        self.configure_security_mode(sps_num=self.sps_num)
        self.wanemsession.execute("ping -s 8972 %s > /dev/null &" % self.tg_ip)
        self.verifyIcmpFlowDetail()
        self.wanemsession.execute("killall -9 ping")
        self.after()

    def verifyIcmpFlowDetail(self):
        self.step.genStep("Get matched ICMP flows.")
        assert_true(
            self.flowscli.verifyFlowsCount(self.spsessions[2], 1, ports=['0'], src_ip=self.wanem_ip,
                                           dst_ip=self.tg_ip))

    def tearDown_Case(self):
        self.step.genStep("Tear down test case")
        self.wanemsession.execute("killall -9 ping")

    def test_portforwarding_dmz_ilrm_icmp_src_ip_dest_ip(self):
        self.systemInboundPortForwardingDMZTemp()
