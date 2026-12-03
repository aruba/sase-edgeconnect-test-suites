import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_nntps
]
class TestAVCAppNameNntps(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4019:Verify Built-in applications:nntps
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_nntps'][0]
        self.ports = self.drive_data['name_nntps'][2]

    def test_AVCAppNameNntps(self):
        self.systemVxoaOverlaysAVC()
