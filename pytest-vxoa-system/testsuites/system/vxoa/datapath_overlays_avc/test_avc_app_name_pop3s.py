import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_pop3s
]
class TestAVCAppNamePop3s(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4028:Verify Built-in applications:pop3s
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_pop3s'][0]
        self.ports = self.drive_data['name_pop3s'][2]
        self.app_name_udp = self.drive_data['name_pop3s'][3]

    def test_AVCAppNamePop3s(self):
        self.systemVxoaOverlaysAVC()
