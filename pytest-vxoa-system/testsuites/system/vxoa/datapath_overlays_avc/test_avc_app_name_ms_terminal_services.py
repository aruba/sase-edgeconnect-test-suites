import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_ms_terminal_services
]
class TestAVCAppNameMsTerminalServices(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4011:Verify Built-in applications:ms_terminal_services
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_ms_terminal_services'][0]
        self.ports = self.drive_data['name_ms_terminal_services'][2]

    def test_AVCAppNameMsTerminalServices(self):
        self.systemVxoaOverlaysAVC()
