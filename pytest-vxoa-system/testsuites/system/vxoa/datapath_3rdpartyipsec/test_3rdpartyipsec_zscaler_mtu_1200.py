import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_mtu_1200
]
class Test3rdPartyIpsecZscalerMTU1200(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42524: Configure 1200 MTU on WAN0; verify 3rd Party IPSec tunnel is up and browsing works.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.public_ip[0]  # <redacted-ip>
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

    def before(self):
        self.step.genStep("Set interface wan0 MTU to 1200.")
        self.spsessions[0].execute("interface wan0 mtu 1200")

    def test_3rdpartyipsec_zscaler_mtu_1200(self):
        self.systemVxoa3rdPartyIpsecTemp()

    def restore(self):
        self.spsessions[0].execute("interface wan0 mtu 1500")
