import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.datapath_overlays_avc_pcap,
    pytest.mark.test_avc_app_name_icmp
]
class TestAVCAppNameIcmp(SystemVxoaOverlaysAVCPcap,TestCase):
    """
    vxoa-3970:Verify Built-in applications:icmp
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_icmp'][0]
        self.pcap = self.drive_data['name_icmp'][1]

    def test_AVCAppNameIcmp(self):
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
        if self.beyond9600:
            self.app_name = "icmp_echo"
        self.systemVxoaOverlaysAVCPcap()
