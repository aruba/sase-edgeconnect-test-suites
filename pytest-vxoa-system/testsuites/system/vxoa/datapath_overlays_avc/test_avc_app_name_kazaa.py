import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_kazaa
]
class TestAVCAppNameKazaa(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3997:Verify Built-in applications:kazaa
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_kazaa'][0]
        self.ports = self.drive_data['name_kazaa'][2]

    def test_AVCAppNameKazaa(self):
        self.systemVxoaOverlaysAVC()
