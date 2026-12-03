import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_sgcp
]
class TestAVCAppNameSgcp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4038:Verify Built-in applications:sgcp
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_sgcp'][0]
        self.ports = self.drive_data['name_sgcp'][2]

    def test_AVCAppNameSgcp(self):
        self.systemVxoaOverlaysAVC()
