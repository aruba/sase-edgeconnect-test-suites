import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec,
    pytest.mark.systemtest_vxoa_ipsec_mini_reg,
    pytest.mark.datapath_ipsec,
    pytest.mark.test_ipsec_with_auth_sha2384_crypto_auto_key_custom_anti_replay_disable
]
class TestIPSecWithAuthSHA2384CryptoAutoKeyCustomAntiReplayDisable(SystemVxoaIPsecTemp, TestCase):
    """
    vxoa-3498:IPSEC Tunnel with Authentication SHA2-384, Encryption Auto, IPSec Key Custom, Anti-Replay Disable
    author: xkong
    """
    def init(self):
        #auth_algorithm =[sha256,sha384,sha1,sha512]
        self.auth_algorithm = self.drive_data['auth_algorithm'][1]
        #crypto_algorithm=[default,aes256,aes128]
        self.crypto_algorithm = self.drive_data['crypto_algorithm'][0]
        #preshare_key=[default,789456123]
        self.preshare_key = self.drive_data['preshare_key'][1]
        #anti_replay=[auto,disable,1024,64]
        self.anti_replay = self.drive_data['anti_replay'][1]
        self.isChangeAuthAlgorithm = True
        self.new_auth_algorithm = self.drive_data['auth_algorithm'][3]

    def test_IPSecWithAuthSHA2384CryptoAutoKeyCustomAntiReplayDisable(self):
        self.systemVxoaIPsecTemp()