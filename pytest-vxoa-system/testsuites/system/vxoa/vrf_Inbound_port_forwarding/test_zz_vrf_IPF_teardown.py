import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_IPF,
    pytest.mark.test_zz_vrf_IPF_teardown
]
class TestVrfIPFTeardown(SystemVrfIPF, TestCase):
    """
    Clear configurations done for IPF test cases.
    author: srath
    """
    def init(self):
        self.interfaces = self.apply_vrf_interfaces
        self.vrfs = ["Default", "Default"]
        self.zones = ["Default", "Default"]
        self.fwmodes = ['AllowAll', 'AllowAll']

    def test_zz_vrf_IPF_teardown(self):
        self.update_deployment_profile_vrf(self.sp1, all_update=False, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones, fwmodes=self.fwmodes)
        self.delete_segments()