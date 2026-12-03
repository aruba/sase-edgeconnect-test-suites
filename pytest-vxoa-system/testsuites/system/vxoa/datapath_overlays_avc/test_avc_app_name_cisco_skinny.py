import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_cisco_skinny
]
class TestAVCAppNameCiscoSkinny(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3903:Verify Built-in applications:cisco_skinny
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_cisco_skinny'][0]
        self.ports = self.drive_data['name_cisco_skinny'][2]

    def test_AVCAppNameCiscoSkinny(self):
        self.systemVxoaOverlaysAVC()
