import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_edonkey
]
class TestAVCAppNameEdonkey(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3956:Verify Built-in applications:edonkey
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_edonkey'][0]
        self.ports = self.drive_data['name_edonkey'][2]

    def test_AVCAppNameEdonkey(self):
        self.systemVxoaOverlaysAVC()
