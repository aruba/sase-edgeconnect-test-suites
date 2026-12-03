import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_ipsec_anti_replay_1024
]
class Test3rdPartyIpsecZscalerIpsecAntiReplay1024(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-45453: Configure IPSec Anti-replay window to 1024; verify tunnel is up and browsing works.

    author: yizhang
    """
    def init(self):
        self.ipsec_replay = self.ipsec_replay_data[0] #1024
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

    def test_3rdpartyipsec_zscaler_ipsec_anti_replay_1024(self):
        self.systemVxoa3rdPartyIpsecTemp()
