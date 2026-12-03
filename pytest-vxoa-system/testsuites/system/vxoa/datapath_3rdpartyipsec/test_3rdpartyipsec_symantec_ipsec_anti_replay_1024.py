import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_ipsec_anti_replay_1024
]
class Test3rdPartyIpsecSymantecIpsecAntiReplay1024(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42448: Set "IPSec anti-replay window"  to 1024; ensure tunnel is up and traffic inside the tunnel.

    author: yizhang
    """
    def init(self):
        self.ipsec_replay = self.ipsec_replay_data[0] #1024
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']

    def test_3rdpartyipsec_symantec_ipsec_anti_replay_1024(self):
        self.systemVxoa3rdPartyIpsecTemp()
