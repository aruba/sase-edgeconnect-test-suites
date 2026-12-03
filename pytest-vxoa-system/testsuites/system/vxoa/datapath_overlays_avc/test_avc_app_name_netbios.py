import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_netbios
]
class TestAVCAppNameNetbios(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4015:Verify Built-in applications:netbios
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_netbios'][0]
        self.ports = self.drive_data['name_netbios'][2]

    def test_AVCAppNameNetbios(self):
        self.systemVxoaOverlaysAVC()
