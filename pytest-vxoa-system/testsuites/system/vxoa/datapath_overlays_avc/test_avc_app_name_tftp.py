import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_tftp
]
class TestAVCAppNametFtp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4086:Verify Built-in applications:tftp
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_tftp'][0]
        self.ports = self.drive_data['name_tftp'][2]

    def test_AVCAppNametFtp(self):
        self.systemVxoaOverlaysAVC()
