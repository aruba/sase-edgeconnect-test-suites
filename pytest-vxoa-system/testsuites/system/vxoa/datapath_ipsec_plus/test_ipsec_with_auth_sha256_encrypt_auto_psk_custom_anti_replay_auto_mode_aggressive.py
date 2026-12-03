import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.datapath_ipsec_plus_mini,
    pytest.mark.test_ipsec_with_auth_sha256_encrypt_auto_psk_custom_anti_replay_auto_mode_aggressive
]
class TestIPSecWithAuthSHA256EnCryptAutoPSKCustomAntiReplayAutoModeAggressive(SystemVxoaIPsecPlusTemp, TestCase):
    """
    VXOA-47986:IPSEC Tunnel with Auth SHA256,Encrypt Auto,PSK Custom,Anti-replay Auto,Exchange Mode Aggressive
    author: Roxanne
    """
    def init(self):
        self.case_num = 39

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_ipsec_with_auth_sha256_encrypt_auto_psk_custom_anti_replay_auto_mode_aggressive(self):
        self.systemVxoaIPsecPlusTemp()
