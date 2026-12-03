import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_002_verify_dhcp_ipv6_and_link_local_address_after_intf_down_and_up_wan0
]
class Test002VerifyDhcpIpv6AndLinkLocalAddressAfterIntfDownAndUpWan0(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75080: Deployment with DHCPv6: Verify DHCP IPv6 and link local address after making interface down and up.

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the Deployment page wan0 interface to get DHCP IPv6 address.
        2. Verify the link local address & DHCP IPv6 address.
        3. Shutdown the interface and verify that there is no link local address.
        4. Bring up the interface and verify the link local address & DHCP IPv6 address.
    """

    def init(self):
        self.wan_intf = self.dep_interfaces[0]                                        # wan0
        self.exp_ipv6_network = self.drive_data['ecva_wan0_dhcpv6_network'][0]        # <redacted-ip>/64
        self.exp_ipv6_range = self.drive_data['ecva_wan0_dhcpv6_range'][0]            # 60-69
        self.label = self.drive_data['all_wan_labels'][0]                             # MPLS1
        self.version = 6

    def test_002_verify_dhcp_ipv6_and_link_local_address_after_intf_down_and_up_wan0(self):
        self.config_dhcp_ip_on_wan_intf(self.sps[0], wan_intf=self.wan_intf, version=self.version, label=self.label)
        time.sleep(60)
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_ipv6_network, ipv6_range=self.exp_ipv6_range,
                                 wan_intf=self.wan_intf)
        self.verify_link_local_address(self.spsessions[0], wan_intf=self.wan_intf)
        self.step.genStep("Shutdown the '%s' interface and verify there is no link local address." % self.wan_intf)
        self.spsessions[0].execute("interface %s shutdown" % self.wan_intf)
        time.sleep(10)
        self.is_intf_shutdown = True
        sh_intf_ret = self.spsessions[0].execute("show interfaces %s" % self.wan_intf)
        sh_intf_link_local_addr = re.findall(r"IPv6 address:(.*fe80::.*)", sh_intf_ret)
        assert_equal(0, len(sh_intf_link_local_addr))
        sps_ifconf_ret = self.spsessions[0].execute("_spsexec ifconfig %s" % self.wan_intf)
        sps_ifconf_link_local_addr = re.findall(r"inet6 addr: (fe80::.*) Scope:Link", sps_ifconf_ret)
        assert_equal(0, len(sps_ifconf_link_local_addr))

        self.step.genStep("Bring up the '%s' interface and verify the link local address." % self.wan_intf)
        self.spsessions[0].execute("no interface %s shutdown" % self.wan_intf)
        self.is_intf_shutdown = False
        time.sleep(30)
        self.verify_link_local_address(self.spsessions[0], wan_intf=self.wan_intf)
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_ipv6_network, ipv6_range=self.exp_ipv6_range,
                                 wan_intf=self.wan_intf)

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
            if self.is_intf_shutdown:
                self.step.genStep("Bring up the '%s' interface." % self.wan_intf)
                self.spsessions[0].execute("no interface %s shutdown" % self.wan_intf)
            self.step.genInfo("Closing the SP sessions")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


