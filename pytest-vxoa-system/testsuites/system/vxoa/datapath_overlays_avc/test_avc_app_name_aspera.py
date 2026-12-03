import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_aspera
]
class TestAVCAppNameAspera(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3894:Verify Built-in applications:aspera
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_aspera'][0]
        self.ports = self.drive_data['name_aspera'][2]

    def test_AVCAppNameAspera(self):
        self.systemVxoaOverlaysAVC()
