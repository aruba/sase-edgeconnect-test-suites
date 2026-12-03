import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec,
    pytest.mark.datapath_ipsec,
    pytest.mark.test_iPSec_with_Auth_SHA512_Crypto_AES256_key_Default_Anti_Replay_Auto
]
class TestIPSecWithAuthSHA2512CryptoAES256KeyDefaultAntiReplayAuto(SystemVxoaIPsecTemp, TestCase):
    """
    vxoa-3444 IPSEC Tunnel with Authentication SHA2-512, Encryption AES256, IPSec Key Default, Anti-Replay Auto
    author: xkong
    """
    def init(self):
        #auth_algorithm =[sha256,sha384,sha1,sha512]
        self.auth_algorithm = self.drive_data['auth_algorithm'][3]
        #crypto_algorithm=[default,aes256,aes128]
        self.crypto_algorithm = self.drive_data['crypto_algorithm'][1]
        #preshare_key=[default,789456123]
        self.preshare_key = self.drive_data['preshare_key'][0]
        #anti_replay=[auto,disable,1024,64]
        self.anti_replay = self.drive_data['anti_replay'][0]
        self.isChangeCryptoAlgorithm = True
        self.new_crypto_algorithm = self.drive_data['crypto_algorithm'][2]

    def test_IPSecWithAuthSHA2512CryptoAES256KeyDefaultAntiReplayAuto(self):
        self.systemVxoaIPsecTemp()