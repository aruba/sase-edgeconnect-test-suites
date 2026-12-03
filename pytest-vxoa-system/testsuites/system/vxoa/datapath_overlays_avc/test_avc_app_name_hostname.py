import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_hostname
]
class TestAVCAppNameHostname(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3966:Verify Built-in applications:hostname
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_hostname'][0]
        self.ports = self.drive_data['name_hostname'][2]

    def test_AVCAppNameHostname(self):
        self.systemVxoaOverlaysAVC()
