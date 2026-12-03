import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_005_verify_wan0_can_get_dhcp_ipv4_from_dhcpv4_server
]
class Test005VerifyWan0CanGetDhcpIpv4FromDhcpv4Server(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75083: Deployment with DHCPv4: Verify wan0 can get dhcp IPV4 ip address from DHCPv4 server

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the Deployment page wan0 interface to get DHCP IPv4 address.
        2. Verify wan0 can get dhcp IPV4 ip address from DHCPv4 server.
    """

    def init(self):
        self.wan_intf = self.dep_interfaces[0]                                        # wan0
        self.exp_ipv4_network = self.drive_data['ecva_wan0_dhcpv4_network'][0]        # <redacted-ip>/24
        self.exp_ipv4_range = self.drive_data['ecva_wan0_dhcpv4_range'][0]            # 51-69
        self.label = self.drive_data['all_wan_labels'][0]                             # MPLS1
        self.version = 4

    def test_005_verify_wan0_can_get_dhcp_ipv4_from_dhcpv4_server(self):
        self.config_dhcp_ip_on_wan_intf(self.sps[0], wan_intf=self.wan_intf, version=self.version, label=self.label)
        time.sleep(60)
        self.verify_ipv4_address(self.spsessions[0], ipv4_network=self.exp_ipv4_network, ipv4_range=self.exp_ipv4_range,
                                 wan_intf=self.wan_intf)

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


