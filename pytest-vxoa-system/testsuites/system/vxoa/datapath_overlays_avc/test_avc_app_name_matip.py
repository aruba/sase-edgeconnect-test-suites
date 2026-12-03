import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_matip
]
class TestAVCAppNameMatip(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4003:Verify Built-in applications:matip
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_matip'][0]
        self.ports = self.drive_data['name_matip'][2]

    def test_AVCAppNameMatip(self):
        self.systemVxoaOverlaysAVC()
