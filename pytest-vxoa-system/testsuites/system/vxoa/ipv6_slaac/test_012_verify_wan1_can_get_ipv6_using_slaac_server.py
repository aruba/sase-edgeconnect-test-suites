import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_012_verify_wan1_can_get_ipv6_using_slaac_server
]
class Test012VerifyWan1CanGetIpv6UsingSlaacServer(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75090: Deployment with SLAAC: Verify wan1 can generate IPv6 ip address with SLAAC server

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the Deployment page wan1 interface to generate IPv6 address with SLAAC server.
        2. Verify wan0 can generate IPv6 ip address with SLAAC server.
    """

    def init(self):
        self.wan_intf = self.dep_interfaces[1]                                       # wan1
        self.exp_ipv6_network = self.drive_data['ecva_wan1_slaac_network'][0]        # <redacted-ip>/64
        self.exp_ipv6_range = self.drive_data['ecva_wan1_slaac_range'][0]            # full
        self.label = self.drive_data['all_wan_labels'][2]                            # INET1

    def test_012_verify_wan1_can_get_ipv6_using_slaac_server(self):
        self.config_slaac_ip_on_wan_intf(self.sps[0], wan_intf=self.wan_intf, label=self.label)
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



