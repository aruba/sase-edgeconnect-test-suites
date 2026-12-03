import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_time
]
class TestAVCAppNameTime(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4088:Verify Built-in applications:time
    author: jiel
    """
    def init(self):
        # Updated name from time to timbuktu, due to meterflow decommission and
        # D25 data updated with new application name with port udp|37
        beyond_910 = compareApplianceVersion(self.spsessions[0], '9.1.0')
        if beyond_910:
            self.app_name = self.drive_data['name_timbuktu1'][0]
            self.ports = self.drive_data['name_timbuktu1'][2]
        else:
            self.app_name = self.drive_data['name_time'][0]
            self.ports = self.drive_data['name_time'][2]

    def test_AVCAppNameTime(self):
        self.systemVxoaOverlaysAVC()
