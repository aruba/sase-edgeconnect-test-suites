import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_datadomain
]
class TestAVCAppNameDatadomain(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3928:Verify Built-in applications:datadomain
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_datadomain'][0]
        self.ports = self.drive_data['name_datadomain'][2]

    def test_AVCAppNameDatadomain(self):
        self.systemVxoaOverlaysAVC()
