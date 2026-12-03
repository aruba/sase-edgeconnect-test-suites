import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_zerto_mgmt
]
class TestAVCAppNameZertoMgmt(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4099:Verify Built-in applications:zerto_mgmt
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_zerto_mgmt'][0]
        self.ports = self.drive_data['name_zerto_mgmt'][2]

    def test_AVCAppNameZertoMgmt(self):
        self.systemVxoaOverlaysAVC()
