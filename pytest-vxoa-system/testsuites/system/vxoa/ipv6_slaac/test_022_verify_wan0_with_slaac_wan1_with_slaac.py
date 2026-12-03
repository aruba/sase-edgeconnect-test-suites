import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_slaac,
    pytest.mark.test_022_verify_wan0_with_slaac_wan1_with_slaac
]
class Test022VerifyWan0WithSlaacWan1WithSlaac(SystemVxoaIPv6SlaacTemp, TestCase):
    """
    VXOA-75100: Verify wan0 interface with SLAAC, wan1 interface with SLAAC IPv6 working

    Supported Version:
    Category/group: ROUTING
    Feature: IPv6 SLAAC
    author: npadala

    steps:
        1. Modify the Deployment page wan0 interface to get SLAAC IPv6 address.
        2. Modify the Deployment page wan1 interface to get SLAAC IPv6 address.
        3. Verify wan0 can generate IPv6 ip address with SLAAC server.
        4. Verify wan1 can generate IPv6 ip address with SLAAC server.
    """

    # Initialize the test case
    def init(self):
        self.exp_wan0_ipv6_network = self.drive_data['ecva_wan0_slaac_network'][0]      # <redacted-ip>/64
        self.exp_wan0_ipv6_range = self.drive_data['ecva_wan0_slaac_range'][0]          # full
        self.exp_wan1_ipv6_network = self.drive_data['ecva_wan1_slaac_network'][0]      # <redacted-ip>/64
        self.exp_wan1_ipv6_range = self.drive_data['ecva_wan1_slaac_range'][0]          # full
        self.labels = self.drive_data['all_wan_labels']

    # Test case to verify wan0 with SLAAC and wan1 with SLAAC
    def test_022_verify_wan0_with_slaac_wan1_with_slaac(self):
        self.config_slaac_ip_on_wan_intf(self.sps[0], wan_intf='wan0', label=self.labels[0])
        self.config_slaac_ip_on_wan_intf(self.sps[0], wan_intf='wan1', label=self.labels[2])
        time.sleep(60)
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_wan0_ipv6_network, ipv6_range=self.exp_wan0_ipv6_range,
                                 wan_intf='wan0')
        self.verify_ipv6_address(self.spsessions[0], ipv6_network=self.exp_wan1_ipv6_network, ipv6_range=self.exp_wan1_ipv6_range,
                                 wan_intf='wan1')

    # Tear down the test case
    def tearDown(self):
        try:
            self.restore_deployment_using_rest(self.sps[0], self.spa_init_org_deployment)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)