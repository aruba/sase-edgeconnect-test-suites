import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_aol_im
]
class TestAVCAppNameAolIm(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3893:Verify Built-in applications:aol_im
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_aol_im'][0]
        self.ports = self.drive_data['name_aol_im'][2]

    def test_AVCAppNameAolIm(self):
        self.systemVxoaOverlaysAVC()
