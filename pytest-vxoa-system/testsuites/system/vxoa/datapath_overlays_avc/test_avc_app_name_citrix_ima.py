import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_citrix_ima
]
class TestAVCAppNameCitrixIma(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3924:Verify Built-in applications:citrix-ima
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_citrix_ima'][0]
        self.ports = self.drive_data['name_citrix_ima'][2]

    def test_AVCAppNameCitrixIma(self):
        self.systemVxoaOverlaysAVC()
