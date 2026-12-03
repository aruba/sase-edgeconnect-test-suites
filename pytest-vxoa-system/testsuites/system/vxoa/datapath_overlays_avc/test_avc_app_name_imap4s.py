import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_imap4s
]
class TestAVCAppNameImap4s(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3978:Verify Built-in applications:imap4s
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_imap4s'][0]
        self.ports = self.drive_data['name_imap4s'][2]

    def test_AVCAppNameImap4s(self):
        self.systemVxoaOverlaysAVC()
