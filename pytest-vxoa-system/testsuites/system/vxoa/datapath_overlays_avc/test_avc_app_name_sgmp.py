import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_sgmp
]
class TestAVCAppNameSgmp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4039:Verify Built-in applications:sgmp
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_sgmp'][0]
        self.ports = self.drive_data['name_sgmp'][2]

    def test_AVCAppNameSgmp(self):
        self.systemVxoaOverlaysAVC()
