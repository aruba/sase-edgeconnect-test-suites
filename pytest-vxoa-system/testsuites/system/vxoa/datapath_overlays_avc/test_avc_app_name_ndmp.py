import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_ndmp
]
class TestAVCAppNameNdmp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4014:Verify Built-in applications:ndmp
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_ndmp'][0]
        self.ports = self.drive_data['name_ndmp'][2]

    def test_AVCAppNameNdmp(self):
        self.systemVxoaOverlaysAVC()
