import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.monitoringdeployment_thresholdsandalarms,
    pytest.mark.TestTCAOptFlowsRising
]
class TestTCAOptFlowsRising(SystemVxoaTCATemp, TestCase):
    """
    vxoa-3044:Verify TCA when opt-flows rising raise-threshold
    author: yizhang
    """
    def init(self):
        self.config_cmds = self.drive_data['opt_flows_rising']
        self.tca_alarm = self.drive_data['tca_alarms'][4]
    
    def test_TCAOptFlowsRising(self):
        self.tca_conf = applianceGet('tca/system')
        self.tcb_conf = applianceGet('tca/system',other_app='yes')

        self.tca_conf['optimized-flows']['dft']['rising']['raiseVal']=2
        self.tca_conf['optimized-flows']['dft']['rising']['clearVal'] = 1

        self.tcb_conf['optimized-flows']['dft']['rising']['raiseVal']=2
        self.tcb_conf['optimized-flows']['dft']['rising']['clearVal'] = 1
        appliancePost('tca/system',self.tca_conf)
        appliancePost('tca/system',self.tcb_conf,other_app='yes')

        self.systemVxoaTCATemp()
