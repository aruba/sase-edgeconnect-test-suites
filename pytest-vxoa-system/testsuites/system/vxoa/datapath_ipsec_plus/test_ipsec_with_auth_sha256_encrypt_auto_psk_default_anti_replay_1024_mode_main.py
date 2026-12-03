import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus,
    pytest.mark.datapath_ipsec_plus_common,
    pytest.mark.test_ipsec_with_auth_sha256_encrypt_auto_psk_default_anti_replay_1024_mode_main
]
class TestIPSecWithAuthSHA256EnCryptAutoPSKDefaultAntiReplay1024ModeMain(SystemVxoaIPsecPlusTemp, TestCase):
    """
    VXOA-47951:IPSEC Tunnel with Auth SHA256,Encrypt Auto,PSK Default,Anti-replay 1024,Exchange Mode Main
    author: Roxanne
    """
    def init(self):
        self.case_num = 3

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_ipsec_with_auth_sha256_encrypt_auto_psk_default_anti_replay_1024_mode_main(self):
        self.systemVxoaIPsecPlusTemp()