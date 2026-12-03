import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_BIO_MAPS,
    pytest.mark.test_vrf_Bio_Map_01_default_OverlayAndBreakoutPolicy
]
class Test_vrf_Bio_Map_01_default_OverlayAndBreakoutPolicy(SystemVrfBioMapUsecasesTemp, TestCase):
    """
    VXOA-56802:
    Verify by default all BIOs are included in Overlay and breakout policy
    on (Routing Segmentation page)
    author: Natasha
    """

    def init(self):
        pass

    def test_vrf_Bio_Map_01_default_OverlayAndBreakoutPolicy(self):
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



