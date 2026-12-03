import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_h_323
]
class TestAVCAppNameH_323(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3964:Verify Built-in applications:h_323
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_h_323'][0]
        self.ports = self.drive_data['name_h_323'][2]

    def test_AVCAppNameH_323(self):
        self.systemVxoaOverlaysAVC()
