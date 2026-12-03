import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_ibm_db2
]
class TestAVCAppNameIbm_db2(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3969:Verify Built-in applications:ibm_db2
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_ibm_db2'][0]
        self.ports = self.drive_data['name_ibm_db2'][2]

    def test_AVCAppNameIbm_db2(self):
        self.systemVxoaOverlaysAVC()
