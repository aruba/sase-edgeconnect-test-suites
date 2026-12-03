import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_rlogin
]
class TestAVCAppNamerLogin(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4034:Verify Built-in applications:rlogin
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_rlogin'][0]
        self.ports = self.drive_data['name_rlogin'][2]

    def test_AVCAppNamerLogin(self):
        self.systemVxoaOverlaysAVC()
