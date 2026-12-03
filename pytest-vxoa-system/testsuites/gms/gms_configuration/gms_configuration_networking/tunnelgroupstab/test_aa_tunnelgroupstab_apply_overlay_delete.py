import pytest
from api.common.gms_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_aa_tunnelgroupstab_apply_overlay_delete
]
class TestTunnelGroupstabApplyOverlayDelete(unittest.TestCase):
    """
    Before Tunnel Groups page start running , delete the related running overlays
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
     
    def test_aa_TunnelGroupstab_Apply_Overlay_Delete(self):
        
        self.step.genStep("it need to delete overlay process before tunnelgroup script start")
        self.gmsrest = GmsRest()
        if list(self.gmsrest.getApplyOverlays().keys()):
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
        else:
            self.gmsrest.delOverlays()
            
    def tearDown(self):
        pass

