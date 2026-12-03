import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ike_encry_aes128_ipsec_encry_aes256
]
class Test3rdPartyIpsecSymantecIkeEncryAes128IpsecEncryAes256(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-46836: Set IKE cryto: aes128; IPSec encryption:aes256; verify tunnel comes up & end to end traffic inside the tuennl.

    author: yizhang
    """
    def init(self):
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ipsec_encryption = self.ipsec_encryption_data[1] #aes256
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ike_encry_aes128_ipsec_encry_aes256(self):
        self.systemVxoa3rdPartyIpsecTemp()
