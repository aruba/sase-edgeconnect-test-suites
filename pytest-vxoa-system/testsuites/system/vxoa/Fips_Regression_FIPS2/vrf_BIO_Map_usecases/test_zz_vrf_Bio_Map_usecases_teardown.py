import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.FIPS_Regression_VRF_FIPS2,
    pytest.mark.test_zz_vrf_bio_map_usecases_teardown_FIPS2
]
class TestVrfBIOMapUsecasesTeardownFIPS2(SystemVrfBioMapUsecasesTemp, TestCase):
    """
    VXOA-56571:
    Clear configurations done for vrf sanity use cases.
    author: Natasha
    """
    def setUp(self):
        self.vrf_init()
        #'''
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.init()
        self.skip_errors = True
        self.step.genInfo("Completed Initial setup")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface_tlan"][1]], vrfs=["Default"], zones=["Default"])

    def test_zz_vrf_bio_map_usecases_teardown_FIPS2(self):
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()