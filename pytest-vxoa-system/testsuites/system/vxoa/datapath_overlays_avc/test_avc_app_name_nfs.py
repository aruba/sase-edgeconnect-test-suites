import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_nfs
]
class TestAVCAppNameNfs(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4017:Verify Built-in applications:nfs
    author: xkong
    """
    def init(self):
        # Updated name from nfs to sun_rpc, due to meterflow decommission and
        # D44 data updated with new application name as per POR-2322
        self.app_name = self.drive_data['name_nfs'][0]
        self.ports = self.drive_data['name_nfs'][2]

    def test_AVCAppNameNfs(self):
        self.systemVxoaOverlaysAVC()
