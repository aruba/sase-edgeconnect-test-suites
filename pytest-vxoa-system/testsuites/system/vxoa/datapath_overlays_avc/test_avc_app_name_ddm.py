import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_ddm
]
class TestAVCAppNameDdm(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3929:Verify Built-in applications:ddm
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_ddm'][0]
        self.ports = self.drive_data['name_ddm'][2]

    def test_AVCAppNameDdm(self):
        self.systemVxoaOverlaysAVC()
