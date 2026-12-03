import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ipsec_anti_replay_auto
]
class Test3rdPartyIpsecSymantecIpsecAntiReplayAuto(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42450: Set "IPSec anti-replay window"  to auto; ensure tunnel is up and traffic inside the tunnel.

    author: yizhang
    """
    def init(self):
        self.ipsec_replay = self.ipsec_replay_data[3] #auto
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ipsec_anti_replay_auto(self):
        if self.beyond831:
            self.step.genStep("IPSec anti-replay windows AUTO is not supported from VXOA 8.3.1.")
        else:
            self.systemVxoa3rdPartyIpsecTemp()
