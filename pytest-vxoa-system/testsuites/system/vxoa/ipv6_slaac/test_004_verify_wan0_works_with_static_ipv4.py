import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_004_verify_wan0_works_with_static_ipv4
]
class Test004VerifyWan0WorksWithStaticIpv4(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75082: Deployment with Static: Verify wan0 works with static IPv4.

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Set IPv4 static address for wan0.
        2. Verify the interface gets IPv4 address.
    """

    def init(self):
        self.ipv4 = self.tb_params['ecva-wan0-ipv4']
        self.next_hop = self.tb_params['wanem-eth2-ipv4']
        self.wan_intf = self.dep_interfaces[0]                  # wan0
        self.version = 4
        self.label = self.drive_data['all_wan_labels'][0]       # MPLS1

    def test_004_verify_wan0_works_with_static_ipv4(self):
        self.config_static_ip_on_wan_intf(self.sps[0], self.ipv4, self.next_hop, wan_intf=self.wan_intf,
                                          version=self.version, label=self.label)
        time.sleep(30)
        self.verify_ipv4_address(self.spsessions[0], exp_ipv4=self.ipv4, wan_intf=self.wan_intf)

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
            self.step.genInfo("Closing the SP sessions")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
