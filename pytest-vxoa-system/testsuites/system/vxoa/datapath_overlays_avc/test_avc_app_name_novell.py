import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_novell
]
class TestAVCAppNameNovell(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4020:Verify Built-in applications:novell
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_novell'][0]
        self.ports = self.drive_data['name_novell'][2]

    def test_AVCAppNameNovell(self):
        self.systemVxoaOverlaysAVC()
