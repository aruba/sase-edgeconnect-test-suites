import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_sql
]
class TestAVCAppNameSql(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4074:Verify Built-in applications:sql
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_sql'][0]
        self.ports = self.drive_data['name_sql'][2]

    def test_AVCAppNameSql(self):
        self.systemVxoaOverlaysAVC()
