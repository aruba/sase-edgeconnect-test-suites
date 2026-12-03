import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_t_120
]
class TestAVCAppNameT120(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4082:Verify Built-in applications:t_120
    author: xkong
    """
    def init(self):
        # Updated name from t_120 to ms_messenger, due to meterflow decommission and
        # D25 data updated with new application name
        beyond_910 = compareApplianceVersion(self.spsessions[0], '9.1.0')
        if beyond_910:
            self.app_name = self.drive_data['name_ms_messenger'][0]
            self.ports = self.drive_data['name_ms_messenger'][2]
        else:
            self.app_name = self.drive_data['name_t_120'][0]
            self.ports = self.drive_data['name_t_120'][2]


    def test_AVCAppNameT120(self):
        self.systemVxoaOverlaysAVC()
