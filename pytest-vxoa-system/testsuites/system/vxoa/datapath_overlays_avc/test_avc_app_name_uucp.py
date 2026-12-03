import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_uucp
]
class TestAVCAppNameUucp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4090:Verify Built-in applications:uucp
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_uucp'][0]
        self.ports = self.drive_data['name_uucp'][2]

    def test_AVCAppNameUucp(self):
        self.systemVxoaOverlaysAVC()
