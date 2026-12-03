import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_ms_zone
]
class TestAVCAppNameMsZone(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4012:Verify Built-in applications:ms_zone
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_ms_zone'][0]
        self.ports = self.drive_data['name_ms_zone'][2]

    def test_AVCAppNameMsZone(self):
        self.systemVxoaOverlaysAVC()
