import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_upgrade,
    pytest.mark.test_upgrade_from_8_dot_0_to_8_dot_1_keep_old_policies,
    pytest.mark.skip()
]
class TestUpgradeFrom8Dot0To8Dot1KeepOldPolicies(SystemVxoaAvcUpgradeTemp,TestCase):
    """
    vxoa-4515:ACL, RP, QP, OP,verify the policy config parameters get transferred from 8.0 to 8.1
    # Start with 8.0 enter, ACL, RP, QP, OP, upgrade to 8.1, verify the policy config parameters get transferred to 8.1
    author: xkong
    """
    def init(self):
        #self.test_version ="<redacted-ip>_60300"
        self.test_version = (lab_credentials.get('ip_0284') + "_63489")
        self.skip_errors = True

    def test_UpgradeFrom8Dot0To8Dot1KeepOldPolicies(self):
        self.systemVxoaAvcUpgradeTemp()
