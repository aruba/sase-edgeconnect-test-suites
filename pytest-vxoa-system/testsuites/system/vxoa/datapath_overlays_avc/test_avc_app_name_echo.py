import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_echo
]
class TestAVCAppNameEcho(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3955:Verify Built-in applications:echo
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_echo'][0]
        self.ports = self.drive_data['name_echo'][2]

    def test_AVCAppNameEcho(self):
        self.systemVxoaOverlaysAVC()
