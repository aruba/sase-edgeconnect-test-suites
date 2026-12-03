import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_shell
]
class TestAVCAppNameShell(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4040:Verify Built-in applications:shell
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_shell'][0]
        self.ports = self.drive_data['name_shell'][2]

    def test_AVCAppNameShell(self):
        self.systemVxoaOverlaysAVC()
