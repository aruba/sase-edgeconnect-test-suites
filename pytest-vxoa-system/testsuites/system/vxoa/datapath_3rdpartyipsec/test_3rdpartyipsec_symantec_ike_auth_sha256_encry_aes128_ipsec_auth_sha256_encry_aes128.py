import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ike_auth_sha256_encry_aes128_ipsec_auth_sha256_encry_aes128
]
class Test3rdPartyIpsecSymantecIkeAuthSha256EncryAes128IpsecAuthSha256EncryAes128(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42434: Set IKE auth:sha256, cryto: aes128; IPSec auth:sha2-256, encryption:aes128; verify tunnel comes up & end to end traffic inside the tuennl.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[1] #sha256
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ipsec_auth = self.ipsec_auth_data[1] #sha256
        self.ipsec_encryption = self.ipsec_encryption_data[3] #aes128
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ike_auth_sha256_encry_aes128_ipsec_auth_sha256_encry_aes128(self):
        self.systemVxoa3rdPartyIpsecTemp()
