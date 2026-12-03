import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_pcmail
]
class TestAVCAppNamePcmail(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4025:Verify Built-in applications:pcmail
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_pcmail'][0]
        self.ports = self.drive_data['name_pcmail'][2]

    def test_AVCAppNamePcmail(self):
        self.systemVxoaOverlaysAVC()
