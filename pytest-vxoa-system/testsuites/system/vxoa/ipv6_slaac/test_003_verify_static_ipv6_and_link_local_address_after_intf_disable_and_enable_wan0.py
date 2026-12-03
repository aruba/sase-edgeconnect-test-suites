import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_003_verify_static_ipv6_and_link_local_address_after_intf_disable_and_enable_wan0,
    pytest.mark.skip()
]
class Test003VerifyStaticIpv6AndLinkLocalAddressAfterIntfDisableAndEnableWan0(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75081: Deployment with Static: Verify link local address and interface ipv6 after making interface disable and enable.
    Disabling this testcase as it is not valid. We should run Linux commands from appliance shell. We should use CLI/UI.
    Please refer VXOA-73906 comments for more details.

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Set IPv6 static address for wan0.
        2. Verify the link local address and interface ipv6 address.
        3. Disable the interface and verify that there is no link local address.
        4. Enable the interface and verify the link local address and interface ipv6 address.
    """

    def init(self):
        self.ipv6 = self.tb_params['ecva-wan0'].split('/')[0]
        self.next_hop = self.tb_params['wanem-eth2'].split('/')[0]
        self.wan_intf = self.dep_interfaces[0]                              # wan0
        self.version = 6
        self.label = self.drive_data['all_wan_labels'][0]                   # MPLS1

    def test_003_verify_static_ipv6_and_link_local_address_after_intf_disable_and_enable_wan0(self):
        self.config_static_ip_on_wan_intf(self.sps[0], self.ipv6, self.next_hop, wan_intf=self.wan_intf,
                                          version=self.version, label=self.label)
        time.sleep(30)
        self.verify_link_local_address(self.spsessions[0], wan_intf=self.wan_intf)
        self.verify_ipv6_address(self.spsessions[0], exp_ipv6=self.ipv6, wan_intf=self.wan_intf)
        self.step.genStep("Disable the '%s' interface and verify there is no link local address." % self.wan_intf)
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("ip link set %s down" % self.wan_intf)
        time.sleep(30)
        self.is_intf_disabled = True
        applianceShellToCli(self.spsessions[0])
        sh_intf_ret = self.spsessions[0].execute("show interfaces %s" % self.wan_intf)
        sh_intf_link_local_addr = re.findall(r"IPv6 address:(.*fe80::.*)", sh_intf_ret)
        assert_equal(0, len(sh_intf_link_local_addr))
        sps_ifconf_ret = self.spsessions[0].execute("_spsexec ifconfig %s" % self.wan_intf)
        sps_ifconf_link_local_addr = re.findall(r"inet6 addr: (fe80::.*) Scope:Link", sps_ifconf_ret)
        assert_equal(0, len(sps_ifconf_link_local_addr))

        applianceCliToShell(self.spsessions[0])
        self.step.genStep("Enable the '%s' interface and verify the link local address." % self.wan_intf)
        self.spsessions[0].execute("ip link set %s up" % self.wan_intf)
        self.is_intf_disabled = False
        time.sleep(30)
        applianceShellToCli(self.spsessions[0])
        self.verify_link_local_address(self.spsessions[0], wan_intf=self.wan_intf)
        self.verify_ipv6_address(self.spsessions[0], exp_ipv6=self.ipv6, wan_intf=self.wan_intf)

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
            if self.is_intf_disabled:
                applianceCliToShell(self.spsessions[0])
                self.step.genStep("Enable the '%s' interface." % self.wan_intf)
                self.spsessions[0].execute("ip link set %s up" % self.wan_intf)
                applianceShellToCli(self.spsessions[0])
            self.step.genInfo("Closing the SP sessions")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


