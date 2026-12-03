import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_27_vrf_Preconfigurtaion_teardown
]
class test_vrf_27_vrf_Preconfigurtaion_teardown(SystemVxoaVrfPreconfigurationtemp, TestCase):
    """
    VXOA-57930:
    Tear Down for VRF Preconfiguration Feature
    Delete Segments >> Delete BIos >> Disbale VRF
    author: Natasha
    """
    def init(self):
        self.interface = [[self.drive_data["apply_vrf_interface"][2]],[self.drive_data["apply_vrf_interface"][1]],[self.drive_data["apply_vrf_interface"][0]]]


    def test_vrf_27_vrf_Preconfigurtaion_teardown(self):
        self.init()
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interface[1], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interface[2], vrfs=["Default"], zones=["Default"])

        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interface[1], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interface[2], vrfs=["Default"], zones=["Default"])

        self.delete_segments()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.step.genStep("Disable VRF")
        post_data = {"enable": False}
        postGmsRestSession(tail_url='vrf/config/enable', post_data=post_data)

