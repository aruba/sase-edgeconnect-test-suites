import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_srdf
]
class TestAVCAppNameSrdf(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4075:Verify Built-in applications:srdf
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_srdf'][0]
        self.ports = self.drive_data['name_srdf'][2]

    def test_AVCAppNameSrdf(self):
        self.systemVxoaOverlaysAVC()
