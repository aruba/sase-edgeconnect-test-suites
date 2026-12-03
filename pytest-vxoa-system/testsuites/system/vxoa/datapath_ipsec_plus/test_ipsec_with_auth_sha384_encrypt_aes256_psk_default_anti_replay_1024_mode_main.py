import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.datapath_ipsec_plus_common,
    pytest.mark.test_ipsec_with_auth_sha384_encrypt_aes256_psk_default_anti_replay_1024_mode_main
]
class TestIPSecWithAuthSHA384EnCryptAES256PSKDefaultAntiReplay1024ModeMain(SystemVxoaIPsecPlusTemp, TestCase):
    """
    VXOA-47956:IPSEC Tunnel with Auth SHA384,Encrypt AES256,PSK Default,Anti-replay 1024,Exchange Mode Main
    author: Roxanne
    """
    def init(self):
        self.case_num = 8

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_ipsec_with_auth_sha384_encrypt_aes256_psk_default_anti_replay_1024_mode_main(self):
        self.systemVxoaIPsecPlusTemp()