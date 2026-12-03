import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_lotus_cc_mail
]
class TestAVCAppNameLotusCcMail(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4001:Verify Built-in applications:lotus_cc_mail
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_lotus_cc_mail'][0]
        self.ports = self.drive_data['name_lotus_cc_mail'][2]

    def test_AVCAppNameLotusCcMail(self):
        self.systemVxoaOverlaysAVC()
