import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.FIPS_Regression_VRF,
    pytest.mark.systemtest_vxoa_FIPS_Reg_path_char,
    pytest.mark.test_FIPS_Reg_path_char_bonded_tunnel_fec_ratio,
    pytest.mark.skip()
]
class TestFIPSRegBondedTunnelFecRatio(SystemVxoaFIPSPathCharTemp, TestCase):
    """
    VXOA-45926: Change FEC ratio for different bonded policies and verify pathchar stats
    author:zdai
    """

    def init(self):
        policyList = [1, 2, 3, 4]
        self.bonding_policy = int(random.choice(policyList))
        self.overlay_name = "fec_ratio"
        self.delay_jitter_loss = "0 0 0"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        #self.capture_packet(appliance_name="fips3a-ecxs", file=filename, interface="mgmt0")
        #self.configLabelsOnSP()
        self.configACLPolicy()
        list = [1, 2, 5, 10, 20]
        slice = int(random.choice(list))
        self.step.genStep("Config Overlay Manager Settings FEC Ratio 1:%s" % slice)
        self.startOverlayManager(selectedFec="enable", fecRatio=slice)
        self.configOverlay()
        self.configureDelayJitterLossOnWanem()
        #self.stop_capture_packet()
        self.verifyStateStep()

    def test_FIPS_Reg_path_char_create_bonded_tunnel_fec_ratio(self):
        #filename = os.path.splitext(os.path.basename(__file__))[0] + ".pcap"
        self.systemVxoaPathCharTemp()