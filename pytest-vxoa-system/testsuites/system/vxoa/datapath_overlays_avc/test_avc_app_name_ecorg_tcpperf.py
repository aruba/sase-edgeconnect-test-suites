import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_ecorg_tcpperf
]
class TestAVCAppNameEcorgTcpperf(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4046:Verify Built-in applications:ecorg_tcpperf
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_ecorg_tcpperf'][0]
        self.ports = self.drive_data['name_ecorg_tcpperf'][2]

    def test_AVCAppNameEcorgTcpperf(self):
        self.systemVxoaOverlaysAVC()
