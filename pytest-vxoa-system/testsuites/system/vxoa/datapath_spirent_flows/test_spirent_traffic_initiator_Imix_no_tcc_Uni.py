import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


logger = logging.getLogger(__name__)
pytestmark = [
    pytest.mark.spirent_layer2_tests_no_tcc,
    pytest.mark.spirent_layer2_performanceNo,
    pytest.mark.test_spirent_traffic_imix_uni_con_no_tcc
]
class TestSpirentTrafficInitiatorNoTccImixUni(SystemVxoaSpirentNoTccTemp, TestCase):
    """
    Generate flows using spirent STC API
    Config TC with tcc file and modify frame rate and size
    author: ekundel
    """
    def init(self):
        self.tMode = 'ipsec'
        self.tunnelType = 'Manual'
        self.frameMode = 'IMIX'
        self.frameSize = 64
        self.frameRate = 20
        self.rateDelta = 10
        self.rateIntervalTime = 60
        self.biDirectional = 0
        self.pkCoalesce = 1
        self.lossWindowHi = 500    # increase rate dropped packet threshold
        self.lossWindowLow = 100    # decrease rate dropped packet threshold
        self.spServerWan = 'wan0'  # 'wan0'  wan1
        self.spClientWan = 'wan0'  # 'bvi0'
        self.numHosts = 1

    def test_SpirentTccTraffic(self):
        self.systemVxoaSpirentNoTccTemp()