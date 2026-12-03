import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_ifcp
]
class TestAVCAppNameIfcp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3976:Verify Built-in applications:ifcp
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_ifcp'][0]
        self.ports = self.drive_data['name_ifcp'][2]

    def test_AVCAppNameIfcp(self):
        self.systemVxoaOverlaysAVC()
