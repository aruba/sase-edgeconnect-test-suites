import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_snapmirror
]
class TestAVCAppNameSnapmirror(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4072:Verify Built-in applications:snapmirror
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_snapmirror'][0]
        self.ports = self.drive_data['name_snapmirror'][2]

    def test_AVCAppNameSnapmirror(self):
        self.systemVxoaOverlaysAVC()
