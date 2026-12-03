import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_congest_wan_pipe_introduce_loss
]
class TestBondedTunnelCongestWanOnBW(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45934: Congest the wan pipe and introduce loss, verify pathchar stats
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "wan_pipe"
        self.delay_jitter_loss = "0 0 5"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configDeployment(maxbw=50000, sp='a')
        self.configDeployment(maxbw=50000, sp='b')
        self.configACLPolicy()
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        self.verifyStateStep()

    def test_path_char_create_bonded_tunnel_congest_wan_introduce_loss(self):
        self.systemVxoaPathCharTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.configDeployment(maxbw=4000, sp='a')
            self.configDeployment(maxbw=4000, sp='b')
            self.__abortSendTrafficsByIperf()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            rmWanemDelay(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[0])
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
