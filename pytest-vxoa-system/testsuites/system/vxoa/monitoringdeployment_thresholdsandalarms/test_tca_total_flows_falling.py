import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.monitoringdeployment_thresholdsandalarms,
    pytest.mark.TestTCATotalFlowsFalling,
    pytest.mark.skip(reason="NA for VX applaince")
]
class TestTCATotalFlowsFalling(SystemVxoaTCATemp, TestCase):
    """
    vxoa-3041:Verify TCA when total flow's falling raise-threshold
    author: yizhang
    """
    def init(self):
        self.config_cmds = self.drive_data['total_flows_falling']
        self.tca_alarm = self.drive_data['tca_alarms'][1]
    
    def test_TCATotalFlowsFalling(self):
        self.systemVxoaTCATemp()
