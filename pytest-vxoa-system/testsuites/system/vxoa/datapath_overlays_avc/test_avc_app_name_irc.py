import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_irc
]
class TestAVCAppNameIrc(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3980:Verify Built-in applications:irc
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_irc'][0]
        self.ports = self.drive_data['name_irc'][2]

    def test_AVCAppNameIrc(self):
        self.systemVxoaOverlaysAVC()
