import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_doom
]
class TestAVCAppNameDoom(SystemVxoaOverlaysAVC,TestCase):
    """
     vxoa-3932:Verify Built-in applications:doom
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_doom'][0]
        self.ports = self.drive_data['name_doom'][2]

    def test_AVCAppNameDoom(self):
        self.systemVxoaOverlaysAVC()
