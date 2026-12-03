import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.monitoringdeployment_thresholdsandalarms,
    pytest.mark.TestTCAWANTransmitFalling,
    pytest.mark.skip(reason="NA for VX applaince")
]
class TestTCAWANTransmitFalling(SystemVxoaTCATemp, TestCase):
    """
    vxoa-3043:Verify TCA when wan-side-tx-throughput falling raise-threshold
    author: yizhang
    """
    def init(self):
        self.config_cmds = self.drive_data['wan_transmit_falling']
        self.tca_alarm = self.drive_data['tca_alarms'][3]
    
    def test_TCAWANTransmitFalling(self):
        self.systemVxoaTCATemp()
