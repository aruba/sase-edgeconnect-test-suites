import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_quake
]
class TestAVCAppNameQuake(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4032:Verify Built-in applications:quake
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_quake'][0]
        self.ports = self.drive_data['name_quake'][2]

    def test_AVCAppNameQuake(self):
        self.systemVxoaOverlaysAVC()
