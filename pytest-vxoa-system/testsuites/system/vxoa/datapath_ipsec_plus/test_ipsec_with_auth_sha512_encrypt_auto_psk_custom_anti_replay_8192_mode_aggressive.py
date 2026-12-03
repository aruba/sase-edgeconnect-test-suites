import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.datapath_ipsec_plus_common,
    pytest.mark.test_ipsec_with_auth_sha512_encrypt_auto_psk_custom_anti_replay_8192_mode_aggressive
]
class TestIPSecWithAuthSHA512EnCryptAutoPSKCustomAntiReplay8192ModeAggressive(SystemVxoaIPsecPlusTemp, TestCase):
    """
    VXOA-47992:IPSEC Tunnel with Auth SHA512,Encrypt Auto,PSK Custom,Anti-replay 8192,Exchange Mode Aggressive
    author: lab_user 
    """
    def init(self):
        self.case_num = 45

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_ipsec_with_auth_sha512_encrypt_auto_psk_custom_anti_replay_8192_mode_aggressive(self):
        self.systemVxoaIPsecPlusTemp()
