import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc03_cgnat_nat_ip
]
class TestCGNATNATIP(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-61587: Testcase to Verify Disable Auto NAT and manually enter the NAT IP address. Verify no duplicate IP alarm is thrown
    features: CGNAT
    author: rbaranwal
    Steps:
    1. Enable NAT with giving public ip as NAT ip for appliances wan interfaces(with overlay applied in setup).
    2. Verify Tunnels are up
    3. Verify no duplicate ip alarm is seen
    """

    def test_tc03_cgnat_nat_ip(self):
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[self.nat_ip])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[self.nat_ip])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[self.nat_ip])

        assert_true(self.verifyTunnels())
        time.sleep(60)
        assert_false(self.verifyAlarms(), "Alarm Interfaces with duplicate IP exists")

    def tearDown(self):
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=[None])
