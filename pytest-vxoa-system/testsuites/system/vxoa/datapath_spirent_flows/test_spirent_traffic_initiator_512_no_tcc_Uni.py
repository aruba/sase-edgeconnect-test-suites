import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


logger = logging.getLogger(__name__)
pytestmark = [
    pytest.mark.spirent_layer2_tests_no_tcc,
    pytest.mark.test_spirent_traffic_from_512_uni_no_tcc
]
class TestSpirentTrafficInitiatorNoTcc512Uni(SystemVxoaSpirentNoTccTemp, TestCase):
    """
    Generate flows using spirent STC API
    Config TC with tcc file
    author: ekundel
    """
    def init(self):
        self.tMode = 'ipsec'
        self.tunnelType = 'Manual'
        self.frameMode = 'FIXED'
        self.frameSize = 512
        self.frameRate = 100
        self.rateDelta = 10
        self.biDirectional = 0
        self.rateIntervalTime = 60
        self.pkCoalesce = 1
        self.lossWindowHi = 1000
        self.lossWindowLow = 100
        self.spServerWan = 'wan0'  # 'wan0'  wan1
        self.spClientWan = 'wan0'  # 'bvi0'
        self.numHosts = 1

    def test_SpirentNoTccTraffic(self):
        self.systemVxoaSpirentNoTccTemp()