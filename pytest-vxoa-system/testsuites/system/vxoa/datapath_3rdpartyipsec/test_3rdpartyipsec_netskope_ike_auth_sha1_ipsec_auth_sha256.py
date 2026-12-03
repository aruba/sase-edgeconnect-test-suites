import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

IKE_VERSION = os.environ['IKE_VERSION'] if "IKE_VERSION" in os.environ else '1'
if IKE_VERSION == "1":
    enabled = False
else:
    enabled = True
pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_netskope,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_netskope_ike_auth_sha1_ipsec_auth_sha256,
    pytest.mark.skip()
]
class Test3rdPartyIpsecNetskopeIkeAuthSha1IpsecAuthSha256(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-53293: Set IKE "Auth-algorithm" to SHA1 & IPSec auth to SHA2-256; verify tunnel comes up and end to end
    traffic works thru tunnel.
    Disabled Netskope testcases for IKEv1 (Netskope recently stopped support for IKEv1).
    
    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_dh = self.ike_dh_data[1] #14
        self.ike_lifetime = self.ike_lifetime_data[3] #480
        self.ike_dpd_delay = self.ike_dpd_delay_data[3]  #10
        self.ike_dpd_retry = self.ike_dpd_retry_data[2]  #3
        self.ike_identifier_type = self.ike_identifier_type_data[2] #fqdn
        self.ike_identifier = self.drive_data['netskope_source_identity'][0] #ecvaes128cbc
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[1] #sha256
        self.ipsec_encryption = self.ipsec_encryption_data[3]  # aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0]  # 14
        self.ipsec_lifetime = self.ipsec_lifetime_data[4] #120

        self.remote_ip = self.drive_data['netskope_remote_ip']

    def test_3rdpartyipsec_netskope_ike_auth_sha1_ipsec_auth_sha256(self):
        self.systemVxoa3rdPartyIpsecTemp()
