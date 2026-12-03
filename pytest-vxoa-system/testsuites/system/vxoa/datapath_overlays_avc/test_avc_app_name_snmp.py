import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_snmp
]
class TestAVCAppNameSnmp(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4073:Verify Built-in applications:snmp
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_snmp'][0]
        self.ports = self.drive_data['name_snmp'][2]

    def test_AVCAppNameSnmp(self):
        self.systemVxoaOverlaysAVC()
