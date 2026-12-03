import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_021_verify_wan0_with_dhcpv4_and_slaac_wan1_with_dhcpv4_and_slaac
]
class Test021VerifyWan0WithDhcpv4AndSlaacWan1WithDhcpv4AndSlaac(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75099: Verify wan0 interface with DHCPv4+SLAAC, wan1 interface with DHCPv4+SLAAC IPv6 working

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the Deployment page wan0 interface to get DHCPv4 and SLAAC addresses.
        2. Modify the Deployment page wan1 interface to get DHCPv4 and SLAAC IPv6 address.
        3. Verify wan0 can get IPv4 address from DHCPv4 and can generate IPv6 address with SLAAC servers.
        3. Verify wan1 can get IPv4 address from DHCPv4 and can generate IPv6 address with SLAAC servers.
    """

    def init(self):
        self.exp_wan0_ipv4_network = self.drive_data['ecva_wan0_dhcpv4_network'][0]     # <redacted-ip>/24
        self.exp_wan0_ipv4_range = self.drive_data['ecva_wan0_dhcpv4_range'][0]         # 51-69
        self.exp_wan0_ipv6_network = self.drive_data['ecva_wan0_slaac_network'][0]      # <redacted-ip>/64
        self.exp_wan0_ipv6_range = self.drive_data['ecva_wan0_slaac_range'][0]          # full
        self.exp_wan1_ipv4_network = self.drive_data['ecva_wan1_dhcpv4_network'][0]     # <redacted-ip>/24
        self.exp_wan1_ipv4_range = self.drive_data['ecva_wan1_dhcpv4_range'][0]         # full
        self.exp_wan1_ipv6_network = self.drive_data['ecva_wan1_slaac_network'][0]      # <redacted-ip>/64
        self.exp_wan1_ipv6_range = self.drive_data['ecva_wan1_slaac_range'][0]          # full
        self.labels = self.drive_data['all_wan_labels']

    def test_021_verify_wan0_with_dhcpv4_and_slaac_wan1_with_dhcpv4_and_slaac(self):
        self.config_dhcpv4_and_slaac_ips_on_wan_intf(self.sps[0], wan_intf='wan0', ipv4_label=self.labels[0],
                                                     ipv6_label=self.labels[1])
        self.config_dhcpv4_and_slaac_ips_on_wan_intf(self.sps[0], wan_intf='wan1', ipv4_label=self.labels[2],
                                                     ipv6_label=self.labels[3])
        time.sleep(60)
        self.verify_ipv4_address(self.spsessions[0], ipv4_network=self.exp_wan0_ipv4_network, ipv4_range=self.exp_wan0_ipv4_range,
                                 wan_intf='wan0', is_secondary_addr=True)
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_wan0_ipv6_network, ipv6_range=self.exp_wan0_ipv6_range,
                                 wan_intf='wan0')
        self.verify_ipv4_address(self.spsessions[0], ipv4_network=self.exp_wan1_ipv4_network, ipv4_range=self.exp_wan1_ipv4_range,
                                 wan_intf='wan1', is_secondary_addr=True)
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_wan1_ipv6_network, ipv6_range=self.exp_wan1_ipv6_range,
                                 wan_intf='wan1')

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

