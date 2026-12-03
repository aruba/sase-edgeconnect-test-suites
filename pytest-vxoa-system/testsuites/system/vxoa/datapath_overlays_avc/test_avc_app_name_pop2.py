import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_pop2
]
class TestAVCAppNamePop2(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4027:Verify Built-in applications:pop
    author: xkong
    """
    def init(self):
        # Updated name from pop to pop2, due to meterflow decommission and
        # D25 data updated with new application name with port tcp|upd|109
        beyond_910 = compareApplianceVersion(self.spsessions[0], '9.1.0')
        if beyond_910:
            self.app_name = self.drive_data['name_pop2'][0]
            self.app_name_udp = self.drive_data['name_pop2'][3]
            self.ports = self.drive_data['name_pop2'][2]
        else:
            self.app_name = self.drive_data['name_pop'][0]
            self.app_name_udp = self.drive_data['name_pop2'][3]
            self.ports = self.drive_data['name_pop'][2]

    def test_AVCAppNamePop2(self):
        self.systemVxoaOverlaysAVC()
