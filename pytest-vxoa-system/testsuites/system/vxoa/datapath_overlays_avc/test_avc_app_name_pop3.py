import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_pop3
]
class TestAVCAppNamePop3(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4027:Verify Built-in applications:pop
    author: xkong
    """
    def init(self):
        # Updated name from pop to pop3, due to meterflow decommission and
        # D25 data updated with new application name with port tcp|upd|110
        beyond_910 = compareApplianceVersion(self.spsessions[0], '9.1.0')
        if beyond_910:
            self.app_name = self.drive_data['name_pop3'][0]
            self.ports = self.drive_data['name_pop3'][2]
            self.app_name_udp = self.drive_data['name_pop3'][3]
        else:
            self.app_name = self.drive_data['name_pop3s'][0]
            self.ports = self.drive_data['name_pop3s'][2]


    def test_AVCAppNamePop3(self):
        self.systemVxoaOverlaysAVC()
