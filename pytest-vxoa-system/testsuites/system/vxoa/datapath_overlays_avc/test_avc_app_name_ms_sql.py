import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_ms_sql
]
class TestAVCAppNameMsSql(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4010:Verify Built-in applications:ms_sql
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_ms_sql'][0]
        self.ports = self.drive_data['name_ms_sql'][2]

    def test_AVCAppNameMsSql(self):
        self.systemVxoaOverlaysAVC()
