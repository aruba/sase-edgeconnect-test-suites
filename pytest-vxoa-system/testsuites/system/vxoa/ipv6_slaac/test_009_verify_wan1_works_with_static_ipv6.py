import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_009_verify_wan1_works_with_static_ipv6
]
class Test009VerifyWan1WorksWithStaticIpv6(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75087: Deployment with Static: Verify wan1 works with static IPv6.

    Supported Version: <redacted-ip>+
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Set IPv6 static address for wan0.
        2. Verify the interface gets ipv6 address.
    """

    def init(self):
        self.ipv6 = self.tb_params['ecva-wan1'].split('/')[0]
        self.next_hop = self.tb_params['vr1-g2'].split('/')[0]
        self.wan_intf = self.dep_interfaces[1]                              # wan1
        self.version = 6
        self.label = self.drive_data['all_wan_labels'][2]                   # INET1

    def test_009_verify_wan1_works_with_static_ipv6(self):
        self.config_static_ip_on_wan_intf(self.sps[0], self.ipv6, self.next_hop, wan_intf=self.wan_intf,
                                          version=self.version, label=self.label)
        time.sleep(30)
        self.verify_ipv6_address(self.spsessions[0], exp_ipv6=self.ipv6, wan_intf=self.wan_intf)

    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
            self.step.genInfo("Closing the SP sessions")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
