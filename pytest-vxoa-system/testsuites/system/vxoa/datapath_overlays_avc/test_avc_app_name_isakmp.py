import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_isakmp
]
class TestAVCAppNameIsakmp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3982:Verify Built-in applications:isakmpl
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_isakmp'][0]
        self.ports = self.drive_data['name_isakmp'][2]

    def test_AVCAppNameIsakmp(self):
        self.systemVxoaOverlaysAVC()
