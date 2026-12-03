import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline,
    pytest.mark.test_portforwarding_dmz_2port_ilrm_subinterface_tcp,
    pytest.mark.skip()
]
class TestPortForwardingDMZ2PortILRMSubinterfaceSrcIPDestIP(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-45419 - Verify DMZ with WAN subinterfaces in routed mode.
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[2]
        self.system_mod = 'inline'
        self.prot = "tcp"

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

    def configSubinterface(self, security_mode):
        self.step.genInfo("Configure sp2 wan1 sub interface.")
        cmds = ["system router rtr4 ip %s /24 nexthop %s vlan 0" % (self.tb_para["SP2_WAN1_SUBIP"], self.tb_para["WANEM2_DPIP2"]),
                "system router rtr4 ip %s outbound-max-bw 2000" % self.tb_para["SP2_WAN1_SUBIP"],
                "system router rtr4 ip %s security-mode %d" % (self.tb_para["SP2_WAN1_SUBIP"], security_mode)]
        for cmd in cmds:
            self.spsessions[2].execute(cmd)

        self.spsessions[2].execute("wr m")

    def sendTraffic(self, prot):
        if prot == "udp":
            self.step.genInfo('nohup iperf -s -u -p %d &' % self.port)
            self.tgsession.execute('nohup iperf -s -u -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -c %s -u -p %d -t 120 &' % (self.tg_ip, self.port))
            self.wanemsession.execute('nohup iperf -B %s -c %s -u -p %d -t 120 &' % (self.wanem_ip, self.tg_ip, self.port))
        elif prot == "tcp":
            self.step.genInfo('nohup iperf -s -p %d &' % self.port)
            self.tgsession.execute('nohup iperf -s -p %d &' % self.port)
            time.sleep(2)
            self.step.genInfo('nohup iperf -B %s -c %s -p %d -t 120 &' % (self.wanem_ip, self.tg_ip, self.port))
            self.wanemsession.execute('nohup iperf -c %s -p %d -t 120 &' % (self.tg_ip, self.port))

        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

    def tearDown_Case(self):
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        self.step.genInfo("Remove sp2 wan1 sub interface.")
        cmds = ["no system router rtr4 ip %s /24 nexthop %s vlan 0" % (
        self.tb_para["SP2_WAN1_SUBIP"], self.tb_para["WANEM2_DPIP2"]),
                "no system router rtr4 ip %s outbound-max-bw 2000" % self.tb_para["SP2_WAN1_SUBIP"],
                "no system router rtr4 ip %s security-mode %d" % (self.tb_para["SP2_WAN1_SUBIP"], self.security_mode)]
        for cmd in cmds:
            self.spsessions[2].execute(cmd)

        self.spsessions[2].execute("wr m")

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        self.before()
        self.configure_security_mode(sps_num=self.sps_num)
        self.configSubinterface(self.security_mode)
        self.verifyFlowsWithDMZ()
        self.security_mode = self.security_modes[2]
        self.configure_security_mode(sps_num=self.sps_num)
        self.configSubinterface(self.security_mode)
        self.verifyFlowsWithDMZ()
        self.after()

    def test_portforwarding_dmz_2port_ilrm_subinterface_tcp(self):
        self.systemInboundPortForwardingDMZTemp()
