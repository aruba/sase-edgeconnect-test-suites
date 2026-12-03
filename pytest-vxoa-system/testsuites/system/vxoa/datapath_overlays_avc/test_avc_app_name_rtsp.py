import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_rtsp
]
class TestAVCAppNameRtsp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4036:Verify Built-in applications:rtsp
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_rtsp'][0]
        self.ports = self.drive_data['name_rtsp'][2]

    def test_AVCAppNameRtsp(self):
        self.systemVxoaOverlaysAVC()
