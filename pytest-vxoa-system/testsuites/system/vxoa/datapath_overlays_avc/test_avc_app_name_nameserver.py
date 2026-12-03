import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_nameserver
]
class TestAVCAppNameNameserver(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4013:Verify Built-in applications:nameserver
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_nameserver'][0]
        self.ports = self.drive_data['name_nameserver'][2]

    def test_AVCAppNameNameserver(self):
        self.systemVxoaOverlaysAVC()
