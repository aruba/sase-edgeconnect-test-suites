import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_ike_ufqdn_mode_aggresive
]
class Test3rdPartyIpsecZscalerIkeUfqdnModeAggresive(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-44913: Set the IKE Identifier=User_FDQN to <redacted-domain> using Aggressive Mode;
                configure same on zScaler side and verify tunnel is up and browsing is fine.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption =  self.ike_encryption_data[0] #aes128
        self.ike_identifier_type = self.ike_identifier_type_data[0] #ufqdn
        self.ike_identifier = self.fqdn[0] #<redacted-email>
        self.ike_mode = self.ike_mode_data[0] #aggressive
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0] #null

    def test_3rdpartyipsec_zscaler_ike_ufqdn_mode_aggresive(self):
        if self.ike_version == '2':
            self.ike_identifier_remote = self.remote_ip
        else:
            self.ike_identifier_remote = ["", ""]
        self.systemVxoa3rdPartyIpsecTemp()
