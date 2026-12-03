import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_timbuktu
]
class TestAVCAppNameTimbuktu(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4087:Verify Built-in applications:timbuktu
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_timbuktu'][0]
        self.ports = self.drive_data['name_timbuktu'][2]

    def test_AVCAppNameTimbuktu(self):
        self.systemVxoaOverlaysAVC()
