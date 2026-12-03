import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_019_verify_wan0_with_dhcpv6_wan1_with_slaac
]
class Test019VerifyWan0WithDhcpv6Wan1WithSlaac(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75097: Verify wan0 interface with DHCPv6, wan1 interface with SLAAC IPv6 working

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the Deployment page wan0 interface to get DHCP IPv6 address.
        2. Modify the Deployment page wan1 interface to get SLAAC IPv6 address.
        3. Verify wan0 can get dhcp IPV6 ip address from DHCPv6 server.
        4. Verify wan1 can generate IPV6 ip address with SLAAC server.
    """

    def init(self):
        self.exp_ipv6_network = self.drive_data['ecva_wan0_dhcpv6_network'][0]        # <redacted-ip>/64
        self.exp_ipv6_range = self.drive_data['ecva_wan0_dhcpv6_range'][0]            # 60-69
        self.exp_slaac_network = self.drive_data['ecva_wan1_slaac_network'][0]        # <redacted-ip>/64
        self.exp_slaac_ipv6_range = self.drive_data['ecva_wan1_slaac_range'][0]       # full
        self.labels = self.drive_data['all_wan_labels']

    def test_019_verify_wan0_with_dhcpv6_wan1_with_slaac(self):
        self.config_dhcp_ip_on_wan_intf(self.sps[0], wan_intf='wan0', version=6, label=self.labels[0])
        self.config_slaac_ip_on_wan_intf(self.sps[0], wan_intf='wan1', label=self.labels[2])
        time.sleep(60)
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_ipv6_network, ipv6_range=self.exp_ipv6_range,
                                 wan_intf='wan0')
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_slaac_network,
                                 ipv6_range=self.exp_slaac_ipv6_range, wan_intf='wan1')

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


