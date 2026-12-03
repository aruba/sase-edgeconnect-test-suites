import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.test_vrf_vti_cleanup
]
class TestVRFVTICleanup(SystemVxoaVRFVTITemp,TestCase):
    """
    VXOA-57710 : Testcase to cleanup environment after vrf vti Feature test.VRF,VTI,IPSEC,BGP,Routing
    author: Nithya Veluswamy
    """

    def test_07_vrf_vti_Cleanup(self):

        self.step.genStep("############## Deleting Segments #########")

        self.delete_segments()

        self.step.genStep("############## Removing applied Overlay #########")

        self.gmsrest.removeApplyOverlay ()

        self.step.genStep("############## Deleting created Overlay #########")

        self.gmsrest.delOverlays()





