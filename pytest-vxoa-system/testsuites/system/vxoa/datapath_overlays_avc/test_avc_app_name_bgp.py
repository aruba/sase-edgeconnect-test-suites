import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_bgp
]
class TestAVCAppNameBgp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3897:Verify Built-in applications:bgp
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_bgp'][0]
        self.ports = self.drive_data['name_bgp'][2]

    def test_AVCAppNameBgp(self):
        self.systemVxoaOverlaysAVC()
