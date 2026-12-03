import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_syslog
]
class TestAVCAppNameSyslog(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4081:Verify Built-in applications:syslog
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_syslog'][0]
        self.ports = self.drive_data['name_syslog'][2]

    def test_AVCAppNameSyslog(self):
        self.systemVxoaOverlaysAVC()
