import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline,
    pytest.mark.test_portforwarding_dmz_ilrm_to_bridge_stateful_snat_src_sub_dest_sub,
    pytest.mark.skip()
]
class TestPortForwardingDMZILRMToBridgeStatefulSNATSrcSubDestSub(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-45415 - Verify Changing deployment mode with new DMZ configuration with traffic.
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.system_mod = 'inline'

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
        srcSubnet = self.change_ip_to_subnet(self.wanem_ip, '24')
        destSubnet = self.change_ip_to_subnet(self.tg_ip, '16')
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

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        self.before()
        self.configure_security_mode(sps_num=self.sps_num)
        self.verifyFlowsWithDMZ()
        self.verifyFlowsWithoutDMZ()
        self.changeApplianceMode(sps_num=self.sps_num, tgsession=self.tgsession, dest_mode='bridge')
        self.configureTG()
        self.port_configuration = [
            {
                "srcSubnet": ("0.0.0.0/0"),
                "destSubnet": "%s/32" % self.tg_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]
        self.verifyFlowsWithDMZ()
        self.after()

    def test_portforwarding_dmz_ilrm_to_bridge_stateful_snat_src_sub_dest_sub(self):
        self.systemInboundPortForwardingDMZTemp()
