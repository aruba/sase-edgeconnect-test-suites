import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_007_verify_wan0_can_get_dhcp_ipv4_and_ipv6_from_dhcpv4_and_slaac_servers
]
class Test007VerifyWan0CanGetDhcpIpv4AndIpv6FromDhcpv4AndSlaacServers(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75085: Deployment with DHCPv4+SLAAC: Verify wan0 can get dhcp IPV4 ip addresses from DHCPv4 server and
    wan0 can generate IPv6 address with SLAAC server.

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the Deployment page wan0 interface to get DHCP IPv4 and IPv6 SLAAC addresses.
        2. Verify wan0 can get dhcp IPv4 address from DHCPv4 server & wan0 can generate IPv6 address with SLAAC server.
    """

    def init(self):
        self.wan_intf = self.dep_interfaces[0]                                        # wan0
        self.exp_ipv4_network = self.drive_data['ecva_wan0_dhcpv4_network'][0]        # <redacted-ip>/24
        self.exp_ipv4_range = self.drive_data['ecva_wan0_dhcpv4_range'][0]            # 51-69
        self.exp_ipv6_network = self.drive_data['ecva_wan0_slaac_network'][0]        # <redacted-ip>/64
        self.exp_ipv6_range = self.drive_data['ecva_wan0_slaac_range'][0]            # full
        self.wan_labels = self.drive_data['all_wan_labels']

    def test_007_verify_wan0_can_get_dhcp_ipv4_and_ipv6_from_dhcpv4_and_slaac_servers(self):
        self.config_dhcpv4_and_slaac_ips_on_wan_intf(self.sps[0], wan_intf=self.wan_intf, ipv4_label=self.wan_labels[1], ipv6_label=self.wan_labels[0])
        time.sleep(60)
        self.verify_ipv4_address(self.spsessions[0], ipv4_network=self.exp_ipv4_network, ipv4_range=self.exp_ipv4_range,
                                 wan_intf=self.wan_intf, is_secondary_addr=True)
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_ipv6_network, ipv6_range=self.exp_ipv6_range,
                                 wan_intf=self.wan_intf)

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


