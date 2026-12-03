import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_pcoip
]
class TestAVCAppNamePcoip(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4026:Verify Built-in applications:pcoip
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_pcoip'][0]
        self.ports = self.drive_data['name_pcoip'][2]

    def test_AVCAppNamePcoip(self):
        self.systemVxoaOverlaysAVC()
