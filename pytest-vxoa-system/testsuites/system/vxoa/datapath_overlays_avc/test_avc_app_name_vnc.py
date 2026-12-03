import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_vnc
]
class TestAVCAppNameVnc(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4091:Verify Built-in applications:vnc
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_vnc'][0]
        self.ports = self.drive_data['name_vnc'][2]

    def test_AVCAppNameVnc(self):
        self.systemVxoaOverlaysAVC()
