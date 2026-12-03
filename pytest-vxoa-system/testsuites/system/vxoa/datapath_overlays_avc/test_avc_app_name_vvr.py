import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_vvr
]
class TestAVCAppNameVvr(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4095:Verify Built-in applications:vvr
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_vvr'][0]
        self.ports = self.drive_data['name_vvr'][2]

    def test_AVCAppNameVvr(self):
        self.systemVxoaOverlaysAVC()
