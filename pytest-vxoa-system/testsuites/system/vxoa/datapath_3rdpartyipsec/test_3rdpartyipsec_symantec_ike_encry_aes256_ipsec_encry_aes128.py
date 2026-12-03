import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ike_encry_aes256_ipsec_encry_aes128
]
class Test3rdPartyIpsecSymantecIkeEncryAes256IpsecEncryAes128(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-46838: Set IKE cryto: aes256; IPSec encryption: aes128; verify tunnel comes up & end to end traffic inside the tuennl.

    author: yizhang
    """
    def init(self):
        self.ike_encryption = self.ike_encryption_data[2] #aes256
        self.ipsec_encryption = self.ipsec_encryption_data[3] #aes128
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ike_encry_aes256_ipsec_encry_aes128(self):
        self.systemVxoa3rdPartyIpsecTemp()
