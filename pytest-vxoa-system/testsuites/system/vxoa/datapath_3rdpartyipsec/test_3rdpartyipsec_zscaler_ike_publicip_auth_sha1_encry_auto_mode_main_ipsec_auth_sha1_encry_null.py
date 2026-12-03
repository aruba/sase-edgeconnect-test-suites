import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_ike_publicip_auth_sha1_encry_auto_mode_main_ipsec_auth_sha1_encry_null
]
class Test3rdPartyIpsecZscalerIkePublicipAuthSha1EncryAutoModeMainIpsecAuthSha1EncryNull(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-45194: Configure tunnel with IKE parameters as, preshared key; Auth:SHA1; Encryption: AES:AUTO; DH:2; lifetime:24 hrs; DPD:30 sec, retry:5;
    IKE Identifier:IPAddress; mode: Main.  Configure IPSec parameters as, Auth:SHA1, Encryption: Null; reply:1024; lifetime:8hrs; PFS:disable.
    Verify tunnel comes up and able to browse over this tunnel.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[1] #auto
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0] #<redacted-ip>
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0] #null

    def test_3rdpartyipsec_zscaler_ike_publicip_auth_sha1_encry_auto_mode_main_ipsec_auth_sha1_encry_null(self):
        self.systemVxoa3rdPartyIpsecTemp()
