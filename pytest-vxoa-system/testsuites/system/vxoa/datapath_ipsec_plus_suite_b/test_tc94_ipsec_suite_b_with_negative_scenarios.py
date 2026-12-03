import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsec_plus_suite_b,
    pytest.mark.datapath_ipsec_plus_common_suite_b,
    pytest.mark.test_tc94_ipsec_suite_b_with_negative_scenarios
]
class TestTc94IpsecSuiteBWithNegativeScenarios(SystemVxoaIPsecPlusSuiteBTemp, TestCase):
    """
    VXOA-63719:IPSEC Tunnel with suite B preset with negative scenarios
    1. Try to Configure the IPSEC tunnel with wrong default parameter set on UUT for gcm128 and peer gcm256 as per the testcase
    2. Check for the tunnel creation to fail,
    3. repeat above steps with different options
    Features Covered: IPSEC Suite B, IPSEC
    author: bharath.g-m
    """
    def init(self):
        self.case_num = 18
        self.peer_case_num = 19
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        time.sleep(10)

    def updateIPSecAndIKEConfiguration(self):
        pass

    def test_tc94_ipsec_suite_b_with_negative_scenarios(self):
        self.systemVxoaIPsecPlusSuiteBTempNegativeBadConfig()
