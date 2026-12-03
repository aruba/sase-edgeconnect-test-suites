import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_pcanywhere
]
class TestAVCAppNamePcanywhere(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4024:Verify Built-in applications:pcanywhere
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_pcanywhere'][0]
        self.ports = self.drive_data['name_pcanywhere'][2]

    def test_AVCAppNamePcanywhere(self):
        self.systemVxoaOverlaysAVC()
