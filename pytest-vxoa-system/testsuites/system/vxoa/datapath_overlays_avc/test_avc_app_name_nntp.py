import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_nntp
]
class TestAVCAppNameNntp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4018:Verify Built-in applications:nntp
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_nntp'][0]
        self.ports = self.drive_data['name_nntp'][2]

    def test_AVCAppNameNntp(self):
        self.systemVxoaOverlaysAVC()
