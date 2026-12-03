import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_ms_media
]
class TestAVCAppNameMsMedia(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4005:Verify Built-in applications:ms_media
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_ms_media'][0]
        self.ports = self.drive_data['name_ms_media'][2]

    def test_AVCAppNameMsMedia(self):
        self.systemVxoaOverlaysAVC()
