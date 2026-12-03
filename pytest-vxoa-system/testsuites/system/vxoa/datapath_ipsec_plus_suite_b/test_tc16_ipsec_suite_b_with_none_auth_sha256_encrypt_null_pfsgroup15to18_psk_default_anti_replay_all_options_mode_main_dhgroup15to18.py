import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus_suite_b,
    pytest.mark.datapath_ipsec_plus_common_suite_b
]
class TestTc16IpsecSuiteBWithNoneAuthSha256EncryptNullPfsgroup15to18PskDefaultAntiReplayAllOptionsModeMainDhgroup15to18(SystemVxoaIPsecPlusSuiteBTemp, TestCase):
    """
    VXOA-63716:IPSEC Tunnel with GCM128 Auth NA,Encrypt AESGCM256, pfs group 19 to 26, PSK Default,Anti-replay with all options disable,1024, 8192, 65536, Exchange Mode Aggressive
    1. Configure the IPSEC tunnels as per the testcase description
    2. Check for the tunnel status, ipsec status via CLI
    3. Check for Critical alarms
    4. Check the traffic and flows
    5. repeat above steps with different options available
    Features Covered: IPSEC Suite B, IPSEC
    author:bharath.g-m
    """
    def init(self):
        self.case_num = 15

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_tc16_ipsec_suite_b_with_none_auth_sha256_encrypt_null_pfsgroup15to18_psk_default_anti_replay_all_options_mode_main_dhgroup15to18(self):
        self.systemVxoaIPsecPlusSuiteBTemp()