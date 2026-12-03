import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_tacacs
]
class TestAVCAppNameTacacs(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4083:Verify Built-in applications:tacacs
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_tacacs'][0]
        self.ports = self.drive_data['name_tacacs'][2]

    def test_AVCAppNameTacacs(self):
        self.systemVxoaOverlaysAVC()
