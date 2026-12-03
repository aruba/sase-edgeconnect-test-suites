import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_vti_temp import SystemVxoaVRFVTITemp


pytestmark = [
    pytest.mark.systemtest_vrf_vti,
    pytest.mark.vrf_vti_gre,
    pytest.mark.test_vrf_vti_gre_cleanup
]
class TestVRFVTIGreCleanup(SystemVxoaVRFVTITemp,TestCase):
    """
    VXOA-59754: Testcase to cleanup environment after vrf vti GRE Feature test.VRF,VTI,GRE,BGP,Routing
    author: Nithya Veluswamy
    """

    def test_199_vrf_vti_gre_Cleanup(self):

        self.step.genStep("############## Deleting Segments #########")

        self.delete_segments()

        self.step.genStep("############## Removing applied Overlay #########")

        self.gmsrest.removeApplyOverlay ()

        self.step.genStep("############## Deleting created Overlay #########")

        self.gmsrest.delOverlays()





