import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_vsphere_replication_ong
]
class TestAVCAppNameSphereReplicationOng(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4094:Verify Built-in applications:vsphere_replication_ong
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_vsphere_replication_ong'][0]
        self.ports = self.drive_data['name_vsphere_replication_ong'][2]

    def test_AVCAppNamevSphereReplicationOng(self):
        self.systemVxoaOverlaysAVC()
