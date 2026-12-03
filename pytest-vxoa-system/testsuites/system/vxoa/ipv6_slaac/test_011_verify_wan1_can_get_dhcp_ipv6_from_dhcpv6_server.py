import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_011_verify_wan1_can_get_dhcp_ipv6_from_dhcpv6_server
]
class Test011VerifyWan1CanGetDhcpIpv6FromDhcpv6Server(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75089: Deployment with DHCPv6: Verify wan1 can get dhcp IPv6 ip address from DHCPv6 server

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        steps:
        1. Modify the Deployment page wan1 interface to get DHCP IPv6 address.
        2. Verify wan0 can get dhcp IPV6 ip address from DHCPv6 server.
    """

    def init(self):
        self.wan_intf = self.dep_interfaces[1]                                        # wan1
        self.exp_ipv6_network = self.drive_data['ecva_wan1_dhcpv6_network'][0]        # <redacted-ip>/64
        self.exp_ipv6_range = self.drive_data['ecva_wan1_dhcpv6_range'][0]            # full
        self.label = self.drive_data['all_wan_labels'][2]                             # INET1
        self.version = 6

    def test_011_verify_wan1_can_get_dhcp_ipv6_from_dhcpv6_server(self):
        self.config_dhcp_ip_on_wan_intf(self.sps[0], wan_intf=self.wan_intf, version=self.version, label=self.label)
        time.sleep(60)
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_ipv6_network, ipv6_range=self.exp_ipv6_range,
                                 wan_intf=self.wan_intf)

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
            self.step.genInfo("Closing the SP sessions")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


