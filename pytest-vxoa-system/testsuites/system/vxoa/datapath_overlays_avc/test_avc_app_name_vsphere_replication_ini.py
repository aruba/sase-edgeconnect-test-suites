import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_vsphere_replication_ini
]
class TestAVCAppNameVsphereReplicationIni(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4093:Verify Built-in applications:vsphere_replication_ini
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_vsphere_replication_ini'][0]
        self.ports = self.drive_data['name_vsphere_replication_ini'][2]

    def test_AVCAppNameVsphereReplicationIni(self):
        self.systemVxoaOverlaysAVC()
