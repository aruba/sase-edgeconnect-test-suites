import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cgnat,
    pytest.mark.test_tc00_cgnat_setup
]
class TestCGNATSetup(SystemVxoaCGNATTemp, TestCase):
    """
    VXOA-61585: Setup script for CGNAT testcases
    features: CGNAT
    author: rbaranwal
    """

    def test_tc00_cgnat_setup(self):
        self.update_deployment_profile(sp=self.sps[0], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[1], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, interfaces=[self.dep_interfaces[0]],
                                       nat_update=True, nat_configs=["auto"])
        for sp in self.sps:
            self.update_deployment_profile(sp=sp)
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO()
        assert_true(self.verifyTunnels())
