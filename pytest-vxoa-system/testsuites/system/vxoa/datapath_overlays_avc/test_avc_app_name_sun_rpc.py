import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_sun_rpc,
    pytest.mark.skip()
]
class TestAVCAppNameSunRpc(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4079:Verify Built-in applications:sun_rpc
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_sun_rpc'][0]
        self.ports = self.drive_data['name_sun_rpc'][2]

    def test_AVCAppNameSunRpc(self):
        self.systemVxoaOverlaysAVC()
