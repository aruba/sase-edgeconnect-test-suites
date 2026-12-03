import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.datapath_ipsec_plus_mini,
    pytest.mark.test_ipsec_with_auth_sha1_encrypt_aes128_psk_default_anti_replay_64_mode_aggressive
]
class TestIPSecWithAuthSHA1EnCryptAES128PSKDefaultAntiReplay64ModeAggressive(SystemVxoaIPsecPlusTemp, TestCase):
    """
    VXOA-47972:IPSEC Tunnel with Auth SHA1,Encrypt AES128,PSK Default,Anti-replay 64,Exchange Mode Aggressive
    author: Roxanne
    """
    def init(self):
        self.case_num = 25

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_ipsec_with_auth_sha1_encrypt_aes128_psk_default_anti_replay_64_mode_aggressive(self):
        self.systemVxoaIPsecPlusTemp()
