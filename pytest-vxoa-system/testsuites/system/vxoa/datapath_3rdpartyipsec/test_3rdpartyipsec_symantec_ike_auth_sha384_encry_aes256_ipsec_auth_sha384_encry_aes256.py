import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ike_auth_sha384_encry_aes256_ipsec_auth_sha384_encry_aes256
]
class Test3rdPartyIpsecSymantecIkeAuthSha384EncryAes256IpsecAuthSha384EncryAes256(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42435: Set IKE auth:sha384, cryto: aes256; IPSec auth:sha2-384, encryption:aes256; verify tunnel comes up & end to end traffic inside the tuennl.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[2] #sha384
        self.ike_encryption = self.ike_encryption_data[2] #aes256
        self.ipsec_auth = self.ipsec_auth_data[2] #sha384
        self.ipsec_encryption = self.ipsec_encryption_data[1] #aes256
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ike_auth_sha384_encry_aes256_ipsec_auth_sha384_encry_aes256(self):
        self.systemVxoa3rdPartyIpsecTemp()
