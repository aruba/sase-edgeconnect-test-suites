import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_bonded_tunnel_qt_keep_alive_time
]
class TestBondedTunnelQuiescentKeepAlive(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45933: Change Quiescent tunnel keep alive time,verify pathchar stats
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "quiescent_KAT"
        self.delay_jitter_loss = "0 0 0"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configQTKeepAliveTime(keepalive=100)
        self.configACLPolicy()
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()


    def test_path_char_create_bonded_tunnel_change_quiescent_tunnel_keep_alive_time(self):
        self.systemVxoaPathCharTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.configQTKeepAliveTime(keepalive=60)
            self.__abortSendTrafficsByIperf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            rmWanemDelay(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[0])
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
