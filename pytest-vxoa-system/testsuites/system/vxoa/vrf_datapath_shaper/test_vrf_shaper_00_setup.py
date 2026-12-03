import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_00_setup
]
class TestShaperSetup(SystemVxoaVrfShaperTemp, TestCase):

    """
    VXOA-58492:Setup for VRF Shaper test cases
    1. Create segments (Red and Blue), enables subnets sharing
    2. Update deployment page
    3. Create BIO
    author: Natasha
    """
    def init(self):
        pass

    def test_vrf_shaper_00_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.add_zones(self.drive_data['all_zones'])
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1],self.drive_data["apply_vrf_interface"][0],"lan2"], vrfs=["Default","Default","Default"], zones=["Default","Default","Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1],self.drive_data["apply_vrf_interface"][0],"lan2"], vrfs=["Default","Default","Default"], zones=["Default","Default","Default"])
