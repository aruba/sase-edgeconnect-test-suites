import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_3par
]
class TestAVCAppName3par(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3890:Verify Built-in applications:3par
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_3par'][0]
        self.ports = self.drive_data['name_3par'][2]

    def test_AVCAppName3par(self):
        self.systemVxoaOverlaysAVC()
