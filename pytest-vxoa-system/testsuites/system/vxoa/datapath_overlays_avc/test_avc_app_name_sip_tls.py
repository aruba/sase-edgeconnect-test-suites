import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_sip_tls
]
class TestAVCAppNameSipTls(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4069:Verify Built-in applications:sip_tls
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_sip_tls'][0]
        self.ports = self.drive_data['name_sip_tls'][2]
        if compareApplianceVersion(self.spsessions[0],'8.3.1'):
            self.app_name_udp = 'sip'
        else:
            self.app_name_udp = 'ringcentral'



    def test_AVCAppNameSipTls(self):
        self.systemVxoaOverlaysAVC()
