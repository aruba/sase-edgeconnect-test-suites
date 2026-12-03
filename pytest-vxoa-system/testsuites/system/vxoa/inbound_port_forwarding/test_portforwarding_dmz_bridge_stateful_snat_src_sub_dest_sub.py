import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz,
    pytest.mark.test_portforwarding_dmz_bridge_stateful_snat_src_sub_dest_sub
]
class TestPortForwardingDMZBridgeStatefulSNATSrcSubDestSub(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-48143 - Verify DMZ configuration with traffic in Bridged Stateful + SNAT FW mode with source sub and dest sub
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.system_mod = 'bridge'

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
        destSubnet = self.change_ip_to_subnet(self.tg_ip, '24')
        self.port_configuration = [
            {
                "srcSubnet": "%s" % srcSubnet,
                "destSubnet": "%s" % destSubnet,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]

    def test_portforwarding_dmz_bridge_stateful_snat_src_sub_dest_sub(self):
        self.systemInboundPortForwardingDMZTemp()
