import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_telnets
]
class TestAVCAppNameTelnets(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4085:Verify Built-in applications:telnets
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_telnets'][0]
        self.ports = self.drive_data['name_telnets'][2]

    def test_AVCAppNameTelnets(self):
        self.systemVxoaOverlaysAVC()
