import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_netvault_replication
]
class TestAVCAppNameNetvaultReplication(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4016:Verify Built-in applications:netvault_replication
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_netvault_replication'][0]
        self.ports = self.drive_data['name_netvault_replication'][2]

    def test_AVCAppNameNetvaultReplication(self):
        self.systemVxoaOverlaysAVC()
