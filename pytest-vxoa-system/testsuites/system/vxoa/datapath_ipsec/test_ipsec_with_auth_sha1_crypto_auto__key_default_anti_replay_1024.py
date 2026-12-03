import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec,
    pytest.mark.systemtest_vxoa_ipsec_mini_reg,
    pytest.mark.datapath_ipsec,
    pytest.mark.test_iPSec_with_Auth_SHA1_Crypto_Auto_key_default_Anti_Replay_1024
]
class TestIPSecWithAuthSHA1CryptoAutoKeyDefaultAntiReplay1024(SystemVxoaIPsecTemp, TestCase):
    """
    vxoa-3433:Verify IPSEC tunnel with auth algorithm sha1 crypto algorithm auto key default anti replay 1024
    author: xkong
    """
    def init(self):
        #auth_algorithm =[sha256,sha384,sha1,sha512]
        self.auth_algorithm = self.drive_data['auth_algorithm'][2]
        #crypto_algorithm=[default,aes256,aes128]
        self.crypto_algorithm = self.drive_data['crypto_algorithm'][0]
        #preshare_key=[default,789456123]
        self.preshare_key = self.drive_data['preshare_key'][0]
        #anti_replay=[auto,disable,1024,64]
        self.anti_replay = self.drive_data['anti_replay'][2]
        self.isChangeAuthAlgorithm = True
        self.new_auth_algorithm = self.drive_data['auth_algorithm'][1]

    def test_IPSecWithAuthSHA1CryptoAutoKeyDefaultAntiReplay1024(self):
        self.systemVxoaIPsecTemp()