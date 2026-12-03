import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_recoverpoint
]
class TestAVCAppNameRecoverpoint(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4033:Verify Built-in applications:recoverpoint
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_recoverpoint'][0]
        self.ports = self.drive_data['name_recoverpoint'][2]

    def test_AVCAppNameRecoverpoint(self):
        self.systemVxoaOverlaysAVC()
