import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


logger = logging.getLogger(__name__)
pytestmark = [
    pytest.mark.spirent_layer2_tests_no_tcc,
    pytest.mark.spirent_layer2_overlay_no_tcc,
    pytest.mark.test_spirent_traffic_overlay_1024_uni_con_no_tcc
]
class TestSpirentTrafficInitiatorNoTccOverlay1024Uni(SystemVxoaSpirentNoTccTemp, TestCase):
    """
    Generate flows using spirent STC API
    Config TC with tcc file and modify frame rate and size
    author: ekundel
    """
    def init(self):
        self.tMode = 'ipsec'
        self.tunnelType = 'Overlay'
        self.frameMode = 'FIXED'
        self.frameSize = 1024
        self.frameRate = 100 # 160
        self.rateDelta = 10
        self.rateIntervalTime = 60
        self.biDirectional = 0
        self.pkCoalesce =1
        self.lossWindowHi = 1000    # increase rate dropped packet threshold
        self.lossWindowLow = 100    # decrease rate dropped packet threshold
        self.spServerWan = 'wan0'  #  wan1 'bvi0'     # Server side is a Bridge mode appliance
        self.spServerLan = 'lan0'  # 'bvi0'
        self.spClientWan = 'wan0'  # 'wan1'     # Client side is an ILRM appliance
        self.spClientLan = 'lan0'
        self.numHosts = 1

    def test_SpirentTccTrafficOverlay(self):
        #self.systemVxoaSpirentNoTccOverlayTemp()
        self.systemVxoaSpirentNoTccTemp()
