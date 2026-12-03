import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_backweb
]
class TestAVCAppNameBackweb(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3896:Verify Built-in applications:backweb
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_backweb'][0]
        self.ports = self.drive_data['name_backweb'][2]

    def test_AVCAppNameBackweb(self):
        self.systemVxoaOverlaysAVC()
