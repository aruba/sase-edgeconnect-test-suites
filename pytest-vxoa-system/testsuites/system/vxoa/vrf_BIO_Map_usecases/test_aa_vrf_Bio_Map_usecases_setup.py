import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_BIO_MAPS,
    pytest.mark.test_aa_vrf_bio_map_usecases_setup
]
class TestVrfBIOMapUsecasesSetup(SystemVrfBioMapUsecasesTemp, TestCase):
    """
    VXOA-56562:Setup for vrf Bio Map.
    1. Create segments (Red and Blue), enables subnets sharing
    2. Update deployment page (Red Segment >> FW >> BIO_zone, Blue Segment >> FW >> INET1_zone
    author: Natasha
    """

    def test_aa_vrf_bio_map_usecases_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.add_zones(self.drive_data['all_zones'])
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1],self.drive_data["apply_vrf_interface"][0]], vrfs=["Red","Blue"], zones=["BIO_zone","INET1_zone"])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1],self.drive_data["apply_vrf_interface"][0]], vrfs=["Red","Blue"], zones=["BIO_zone","INET1_zone"])



