import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_filenet
]
class TestAVCAppNameFilenet(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3960:Verify Built-in applications:filenet
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_filenet'][0]
        self.ports = self.drive_data['name_filenet'][2]

    def test_AVCAppNameFilenet(self):
        self.systemVxoaOverlaysAVC()
