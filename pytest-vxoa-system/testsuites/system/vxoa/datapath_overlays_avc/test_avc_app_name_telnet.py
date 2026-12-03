import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_telnet
]
class TestAVCAppNameTelnet(SystemVxoaOverlaysAVC,TestCase):
    """
    vvxoa-4084:Verify Built-in applications:telnet
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_telnet'][0]
        self.ports = self.drive_data['name_telnet'][2]

    def test_AVCAppNameTelnet(self):
        self.systemVxoaOverlaysAVC()
