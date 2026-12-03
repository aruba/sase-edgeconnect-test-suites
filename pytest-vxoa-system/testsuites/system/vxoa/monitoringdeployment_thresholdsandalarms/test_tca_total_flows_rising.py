import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.monitoringdeployment_thresholdsandalarms,
    pytest.mark.TestTCATotalFlowsRising
]
class TestTCATotalFlowsRising(SystemVxoaTCATemp, TestCase):
    """
    vxoa-3040:Verify TCA when total flow's rising raise-threshold
    author: yizhang
    """
    def init(self):
        self.config_cmds = self.drive_data['total_flows_rising']
        self.tca_alarm = self.drive_data['tca_alarms'][0]
    
    def test_TCATotalFlowsRising(self):
        self.systemVxoaTCATemp()
