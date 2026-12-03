import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_isns
]
class TestAVCAppNameIsns(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3984:Verify Built-in applications:isns
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_isns'][0]
        self.ports = self.drive_data['name_isns'][2]

    def test_AVCAppNameIsns(self):
        self.systemVxoaOverlaysAVC()
