import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus_suite_b,
    pytest.mark.datapath_ipsec_plus_common_suite_b
]
class TestTc02IpsecSuiteBWithGcm256AuthNaEncryptAesgcm256PskDefaultAntiReplayAllOptionsModeAggressive(SystemVxoaIPsecPlusSuiteBTemp, TestCase):
    """
    VXOA-63702:IPSEC Tunnel with GCM256 Auth NA,Encrypt AESGCM256,PSK Default,Anti-replay all options disable,1024, 8192, 65536, Exchange Mode Aggressive
    1. Configure the IPSEC tunnels as per the testcase description
    2. Check for the tunnel status, ipsec status via CLI
    3. Check for Critical alarms
    4. Check the traffic and flows
    5. repeat above steps with different options available
    Features Covered: IPSEC Suite B, IPSEC
    author:bharath.g-m
    """
    def init(self):
        self.case_num = 1

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_tc02_ipsec_suite_b_with_gcm256_auth_na_encrypt_aesgcm256_psk_default_anti_replay_all_options_mode_aggressive(self):
        self.systemVxoaIPsecPlusSuiteBTemp()