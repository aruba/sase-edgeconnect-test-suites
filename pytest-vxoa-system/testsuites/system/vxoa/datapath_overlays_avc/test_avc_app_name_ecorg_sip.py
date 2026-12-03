import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_sip
]
class TestAVCAppNameSip(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4068:Verify Built-in applications:sip
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_sip'][0]
        self.ports = self.drive_data['name_sip'][2]

    def test_AVCAppNameSip(self):
        self.systemVxoaOverlaysAVC()
