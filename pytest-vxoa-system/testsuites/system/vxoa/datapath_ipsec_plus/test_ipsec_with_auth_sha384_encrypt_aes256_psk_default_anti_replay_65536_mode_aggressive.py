import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.datapath_ipsec_plus_common,
    pytest.mark.test_ipsec_with_auth_sha384_encrypt_aes256_psk_default_anti_replay_65536_mode_aggressive
]
class TestIPSecWithAuthSHA384EnCryptAES256PSKDefaultAntiReplay65536ModeAggressive(SystemVxoaIPsecPlusTemp, TestCase):
    """
    VXOA-47979:IPSEC Tunnel with Auth SHA384,Encrypt AES256,PSK Default,Anti-replay 65536,Exchange Mode Aggressive
    author: lab_user
    """
    def init(self):
        self.case_num = 32

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_ipsec_with_auth_sha384_encrypt_aes256_psk_default_anti_replay_65536_mode_aggressive(self):
        self.systemVxoaIPsecPlusTemp()
