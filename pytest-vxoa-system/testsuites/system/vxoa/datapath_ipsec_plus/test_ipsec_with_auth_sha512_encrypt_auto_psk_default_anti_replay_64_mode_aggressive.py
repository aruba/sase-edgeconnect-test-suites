import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.datapath_ipsec_plus_mini,
    pytest.mark.test_ipsec_with_auth_sha512_encrypt_auto_psk_default_anti_replay_64_mode_aggressive
]
class TestIPSecWithAuthSHA512EnCryptAutoPSKDefaultAntiReplay64ModeAggressive(SystemVxoaIPsecPlusTemp, TestCase):
    """
    VXOA-47980:IPSEC Tunnel with Auth SHA512,Encrypt Auto,PSK Default,Anti-replay 64,Exchange Mode Aggressive
    author: Roxanne
    """
    def init(self):
        self.case_num = 33

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_ipsec_with_auth_sha512_encrypt_auto_psk_default_anti_replay_64_mode_aggressive(self):
        self.systemVxoaIPsecPlusTemp()
