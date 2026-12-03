import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc08_cgnat_duplicate_ip
]
class TestCGNATDuplicateIP(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-61590: Testcase to Verify Duplicate IPs on two different appliances with behind NAT flag disabled ->
                Alarm should be thrown
    features: CGNAT
    author: rbaranwal
    Steps:
    1. Disable behind NAT for appliance wan interfaces(with overlay applied in setup).
    2. Verify duplicate ip alarm is present
    """

    def test_tc08_cgnat_duplicate_ip(self):
        self.update_deployment_profile(sp=self.sps[2], all_update=False, ip_update=True,
                                       interfaces=[self.dep_interfaces[0]], ips=[self.wan0_ip])
        time.sleep(120)
        assert_true(self.verifyAlarms(), "Alarm Interfaces with duplicate IP is not seen")

    def tearDown(self):
        self.update_deployment_profile(sp=self.sps[2], all_update=False, ip_update=True,
                                       interfaces=[self.dep_interfaces[0]], ips=[self.wan1_ip])
