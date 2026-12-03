import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_irc_ssl
]
class TestAVCAppNameIrcSsl(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3981:Verify Built-in applications:irc_ssl
    author: xkong
    """
    def init(self):
        # Updated name from ircs to irc_ssl, due to meterflow decommission and
        # D25 data updated with new application name
        self.app_name = self.drive_data['name_irc_ssl'][0]
        self.ports = self.drive_data['name_irc_ssl'][2]

    def test_AVCAppNameIrcSsl(self):
        self.systemVxoaOverlaysAVC()
