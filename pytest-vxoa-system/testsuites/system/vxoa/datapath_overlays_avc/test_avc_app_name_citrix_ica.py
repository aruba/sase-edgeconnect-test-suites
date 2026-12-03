import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_citrix_ica
]
class TestAVCAppNameCitrixIca(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3923:Verify Built-in applications:citrix-ica
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_citrix_ica'][0]
        self.ports = self.drive_data['name_citrix_ica'][2]

    def test_AVCAppNameCitrixIca(self):
        self.systemVxoaOverlaysAVC()
