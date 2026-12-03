import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_zerto_replication
]
class TestAVCAppNameZertoReplications(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4100:Verify Built-in applications:zerto_replication
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_zerto_replication'][0]
        self.ports = self.drive_data['name_zerto_replication'][2]

    def test_AVCAppNameZertoReplication(self):
        self.systemVxoaOverlaysAVC()
