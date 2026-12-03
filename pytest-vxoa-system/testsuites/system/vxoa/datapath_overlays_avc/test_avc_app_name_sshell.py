import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_sshell
]
class TestAVCAppNameSshell(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4077:Verify Built-in applications:sshell
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_sshell'][0]
        self.ports = self.drive_data['name_sshell'][2]

    def test_AVCAppNameSshell(self):
        self.systemVxoaOverlaysAVC()
