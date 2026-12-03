import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_ipsec_anti_replay_auto
]
class Test3rdPartyIpsecZscalerIpsecAntiReplayAuto(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-45454: Configure IPSec Anti-replay window to Auto; verify tunnel is up and browsing works.

    author: yizhang
    """
    def init(self):
        self.ipsec_replay = self.ipsec_replay_data[3] #auto
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

    def test_3rdpartyipsec_zscaler_ipsec_anti_replay_auto(self):
        if self.beyond831:
            self.step.genStep("IPSec anti-replay windows AUTO is not supported from VXOA 8.3.1.")
        else:
            self.systemVxoa3rdPartyIpsecTemp()
