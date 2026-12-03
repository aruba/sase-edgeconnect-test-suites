import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_dns
]
class TestAVCAppNameDns(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3931:Verify Built-in applications:dns
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_dns'][0]
        self.ports = self.drive_data['name_dns'][2]

    def test_AVCAppNameDns(self):
        self.systemVxoaOverlaysAVC()
