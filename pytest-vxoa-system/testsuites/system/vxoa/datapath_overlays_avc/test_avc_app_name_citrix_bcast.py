import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_citrix_bcast,
    pytest.mark.skip()
]
class TestAVCAppNameCitrixBcast(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3921:Verify Built-in applications:citrix-bcast
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_citrix_bcast'][0]
        self.ports = self.drive_data['name_citrix_bcast'][2]

    def test_AVCAppNameCitrixBcast(self):
        self.systemVxoaOverlaysAVC()
