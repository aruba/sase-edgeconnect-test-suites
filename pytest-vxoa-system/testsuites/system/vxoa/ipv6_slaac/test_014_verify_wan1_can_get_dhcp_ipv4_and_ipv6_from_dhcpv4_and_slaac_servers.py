import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_014_verify_wan1_can_get_dhcp_ipv4_and_ipv6_from_dhcpv4_and_slaac_servers
]
class Test014VerifyWan1CanGetDhcpIpv4AndIpv6FromDhcpv4AndSlaacServers(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75092: Deployment with DHCPv4+SLAAC: Verify wan1 can get dhcp IPV4 address from DHCPv4 and
    can generate IPv6 address with SLAAC server.

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the Deployment page wan1 interface to get DHCP IPv4 and IPv6 SLAAC addresses.
        2. Verify wan1 can get dhcp IPv4 address from DHCPv4 & can generate IPv6 address using SLAAC servers.
    """

    def init(self):
        self.wan_intf = self.dep_interfaces[1]                                        # wan1
        self.exp_ipv4_network = self.drive_data['ecva_wan1_dhcpv4_network'][0]        # <redacted-ip>/24
        self.exp_ipv4_range = self.drive_data['ecva_wan1_dhcpv4_range'][0]            # full
        self.exp_ipv6_network = self.drive_data['ecva_wan1_slaac_network'][0]         # <redacted-ip>/64
        self.exp_ipv6_range = self.drive_data['ecva_wan1_slaac_range'][0]             # full
        self.wan_labels = self.drive_data['all_wan_labels']

    def test_014_verify_wan1_can_get_dhcp_ipv4_and_ipv6_from_dhcpv4_and_slaac_servers(self):
        self.config_dhcpv4_and_slaac_ips_on_wan_intf(self.sps[0], wan_intf=self.wan_intf, ipv4_label=self.wan_labels[3], ipv6_label=self.wan_labels[2])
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


