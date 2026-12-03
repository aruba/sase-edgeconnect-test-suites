import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.FIPS_Regression_VRF_FIPS2,
    pytest.mark.test_vrf_Bio_Map_01_default_OverlayAndBreakoutPolicy_FIPS2
]
class Test_vrf_Bio_Map_01_default_OverlayAndBreakoutPolicyFIPS2(SystemVrfBioMapUsecasesTemp, TestCase):
    """
    VXOA-56802:
    Verify by default all BIOs are included in Overlay and breakout policy
    on (Routing Segmentation page)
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

    def init(self):
        pass

    def test_vrf_Bio_Map_01_default_OverlayAndBreakoutPolicy_FIPS2(self):
        self.step.genStep("Creating 1 overlays")
        self.createBIO_vrf()
        self.step.genStep("Verify BIO 1 is Included by default")
        segOverlay = self.get_segOverlay()
        self.verify_segOverlay(segOverlay)
        self.step.genStep("Creating 2 overlays")
        self.createBIO_vrf(count = 2)
        self.step.genStep("Verify All BIOs are Included by default")
        segOverlay = self.get_segOverlay()
        self.verify_segOverlay(segOverlay)
        self.step.genStep("Creating Max. no. overlays")
        self.createBIO_vrf(count = 7)
        self.step.genStep("Verify All BIOs are Included by default")
        segOverlay = self.get_segOverlay()
        self.verify_segOverlay(segOverlay)



