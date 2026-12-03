import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus_suite_b,
    pytest.mark.datapath_ipsec_plus_common_suite_b
]
class TestTc09IpsecSuiteBWithNoneAuthSha1EncryptAes128PskDefaultAntiReplayAllOptionsModeMain(SystemVxoaIPsecPlusSuiteBTemp, TestCase):
    """
    VXOA-63709:IPSEC Tunnel with suite B preset to None, Auth SHA1, Encrypt AES128, PSK Default,Anti-replay with all options disable,1024, 8192, 65536, Exchange Mode Aggressive
    1. Configure the IPSEC tunnels as per the testcase description
    2. Check for the tunnel status, ipsec status via CLI
    3. Check for Critical alarms
    4. Check the traffic and flows
    5. repeat above steps with different options available
    Features Covered: IPSEC Suite B, IPSEC
    author:bharath.g-m
    """
    def init(self):
        self.case_num = 8

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_tc09_ipsec_suite_b_with_none_auth_sha1_encrypt_aes128_psk_default_anti_replay_all_options_mode_main(self):
        self.systemVxoaIPsecPlusSuiteBTemp()