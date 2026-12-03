import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.monitoringdeployment_thresholdsandalarms,
    pytest.mark.TestTCAWANTransmitRising
]
class TestTCAWANTransmitRising(SystemVxoaTCATemp, TestCase):
    """
    vxoa-3042:Verify TCA when wan-side-tx-throughput rising raise-threshold
    author: yizhang
    """
    def init(self):
        self.config_cmds = self.drive_data['wan_transmit_rising']
        self.tca_alarm = self.drive_data['tca_alarms'][2]
    
    def test_TCAWANTransmitRising(self):
        self.systemVxoaTCATemp()
