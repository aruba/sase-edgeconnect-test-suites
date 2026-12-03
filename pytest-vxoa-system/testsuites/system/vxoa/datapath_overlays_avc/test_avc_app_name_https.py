import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_https
]
class TestAVCAppNameHttps(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3968:Verify Built-in applications:https
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_https'][0]
        self.ports = self.drive_data['name_https'][2]

    def test_AVCAppNameHttps(self):
        self.systemVxoaOverlaysAVC()
