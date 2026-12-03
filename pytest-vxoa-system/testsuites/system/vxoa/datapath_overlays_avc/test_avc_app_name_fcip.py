import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_fcip
]
class TestAVCAppNameFcip(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3959:Verify Built-in applications:fcip
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_fcip'][0]
        self.ports = self.drive_data['name_fcip'][2]

    def test_AVCAppNameFcip(self):
        self.systemVxoaOverlaysAVC()
