import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_bluearc
]
class TestAVCAppNameBluearc(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3899:Verify Built-in applications:bluearc
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_bluearc'][0]
        self.ports = self.drive_data['name_bluearc'][2]

    def test_AVCAppNameBluearc(self):
        self.systemVxoaOverlaysAVC()
