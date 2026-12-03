import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_ha_ipsec_change_bio_config
]
class TestPathCharHAIpsecChangeBioConfig(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45937: Change the traffic class, LAN DSCP and WAN DSCP for BIO,verify pathchar stats
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "bio_config"
        self.delay_jitter_loss = "30 50 70"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec.")
        self.startOverlayManager(mode="ipsec")
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        time.sleep(20)
        self.verifyStateStep()
        self.step.genStep("Change configurations for BIO.")
        data = {"boostTraffic": True,
                "lanDscp": "be",
                "wanDscp": "be",
                "trafficClass": "3"
                }
        self.gmsrest.updateOverlay(self.ol_id, data)
        time.sleep(60)
        self.verifyStateStep()

    def test_path_char_create_bonded_tunnel_ha_ipsec_change_bio_config(self):
        self.systemVxoaPathCharTemp()