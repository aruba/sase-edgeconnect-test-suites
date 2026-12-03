import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_017_verify_wan0_with_dhcpv4_wan1_with_dhcpv6
]
class Test017VerifyWan0WithDhcpv4Wan1WithDhcpv6(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75095: Verify wan0 interface with DHCPv4, wan1 interface with DHCPv6 working

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the Deployment page wan0 interface to get DHCP IPv4 address.
        2. Modify the Deployment page wan1 interface to get DHCP IPv6 address.
        3. Verify wan0 can get dhcp IPV4 ip address from DHCPv4 server.
        4. Verify wan1 can get dhcp IPV6 ip address from DHCPv6 server.
    """

    def init(self):
        self.exp_ipv4_network = self.drive_data['ecva_wan0_dhcpv4_network'][0]        # <redacted-ip>/24
        self.exp_ipv4_range = self.drive_data['ecva_wan0_dhcpv4_range'][0]            # 51-69
        self.exp_ipv6_network = self.drive_data['ecva_wan1_dhcpv6_network'][0]        # <redacted-ip>/64
        self.exp_ipv6_range = self.drive_data['ecva_wan1_dhcpv6_range'][0]            # full
        self.labels = self.drive_data['all_wan_labels']

    def test_017_verify_wan0_with_dhcpv4_wan1_with_dhcpv6(self):
        self.config_dhcp_ip_on_wan_intf(self.sps[0], wan_intf='wan0', version=4, label=self.labels[0])
        self.config_dhcp_ip_on_wan_intf(self.sps[0], wan_intf='wan1', version=6, label=self.labels[2])
        time.sleep(60)
        self.verify_ipv4_address(self.spsessions[0], ipv4_network=self.exp_ipv4_network, ipv4_range=self.exp_ipv4_range,
                                 wan_intf='wan0')
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_ipv6_network, ipv6_range=self.exp_ipv6_range,
                                 wan_intf='wan1')

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


