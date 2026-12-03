import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.datapath_ipsec_plus_common,
    pytest.mark.test_ipsec_with_auth_sha512_encrypt_auto_psk_custom_anti_replay_disable_mode_main
]
class TestIPSecWithAuthSHA512EnCryptAutoPSKCustomAntiReplayDisableModeMain(SystemVxoaIPsecPlusTemp, TestCase):
    """
    VXOA-47969:IPSEC Tunnel with Auth SHA512,Encrypt Auto,PSK Custom,Anti-replay Disable,Exchange Mode Main
    author: Roxanne
    """
    def init(self):
        self.case_num = 21

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_ipsec_with_auth_sha512_encrypt_auto_psk_custom_anti_replay_disable_mode_main(self):
        self.systemVxoaIPsecPlusTemp()