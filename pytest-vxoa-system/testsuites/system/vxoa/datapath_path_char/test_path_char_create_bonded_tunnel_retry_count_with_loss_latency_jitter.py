import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_bonded_tunnel_retry_count
]
class TestBondedTunnelRetryCount(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45918: Change the retry count with loss, latency and jitter, and verify pathchar stats
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "retry_count"
        self.delay_jitter_loss = "100 100 5"
        self.ratio_low = 4
        self.ratio_high = 20
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings retry count 60")
        self.startOverlayManager(retryCount=60)
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        if self.beyond8196:
            self.verifyStateStep()
        else:
            self.step.genStep('1.Verify pathchar on appliance TX state is Send,RX state is receive')
            self.sendIperfTraffic()
            time.sleep(10)
            self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
            self.step.genStep('2.Verify pathchar after 1min, TX state is Short Idle,RX state is Idle')
            time.sleep(65)
            self.verifyPathchar(self.spsessions[0], txstate='Short Idle', rxstate="Idle")
            self.step.genStep('3.Verify pathchar send traffic again, TX state is Send,RX state is Receive')
            self.sendIperfTraffic()
            time.sleep(10)
            self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")
            self.step.genStep('4.Verify pathchar after 6min TX state is Long Idle,RX state is Idle')
            time.sleep(370)
            self.verifyPathchar(self.spsessions[0], txstate='Long Idle', rxstate="Idle")
            self.step.genStep('5.Verify pathchar send traffic again, TX state is Short Idle,RX state is Idle')
            self.sendIperfTraffic()
            time.sleep(10)
            self.verifyPathchar(self.spsessions[0], txstate="Send", rxstate="Receive")

    def test_path_char_create_bonded_tunnel_retry_count_with_loss_latency_jitter(self):
        self.systemVxoaPathCharTemp()