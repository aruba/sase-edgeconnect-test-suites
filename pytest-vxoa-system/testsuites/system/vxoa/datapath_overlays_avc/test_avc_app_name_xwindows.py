import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_xwindows
]
class TestAVCAppNameXwindows(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4096:Verify Built-in applications:xwindows
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_xwindows'][0]
        self.ports = self.drive_data['name_xwindows'][2]

    def test_AVCAppNameXwindows(self):
        self.systemVxoaOverlaysAVC()
