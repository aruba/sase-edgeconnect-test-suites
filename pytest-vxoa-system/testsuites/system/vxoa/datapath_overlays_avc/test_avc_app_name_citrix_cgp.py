import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_citrix_cgp
]
class TestAVCAppNameCitrixCgp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3922:Verify Built-in applications:citrix-cgp
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_citrix_cgp'][0]
        self.ports = self.drive_data['name_citrix_cgp'][2]

    def test_AVCAppNameCitrixCgp(self):
        self.systemVxoaOverlaysAVC()
