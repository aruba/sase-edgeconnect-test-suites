import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_vplex
]
class TestAVCAppNameVplex(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4092:Verify Built-in applications:vplex
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_vplex'][0]
        self.ports = self.drive_data['name_vplex'][2]

    def test_AVCAppNameVplex(self):
        self.systemVxoaOverlaysAVC()
