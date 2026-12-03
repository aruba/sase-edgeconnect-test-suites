import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline_mini,
    pytest.mark.test_portforwarding_dmz_ilrm_stateful_src_ip_dest_ip_with_reboot,
    pytest.mark.skip()
]
class TestPortForwardingDMZILRMStatefulSrcSubDestIPWithReboot(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-45407 - Verify DMZ with traffic after reboot
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[2]
        self.system_mod = 'inline'
        self.reboot_appliance = True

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

    def test_portforwarding_dmz_ilrm_stateful_src_ip_dest_ip_with_reboot(self):
        self.systemInboundPortForwardingDMZTemp()
