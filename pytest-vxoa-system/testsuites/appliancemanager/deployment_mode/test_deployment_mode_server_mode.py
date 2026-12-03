import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_server_mode
]
class TestDeploymentModeServerMode(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-160: Verify mode: Server mode
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode = self.dep.el['button def_server']
        label = self.genWLB()
        nat = False
        self.new_conf = [label, nat]
        
    def test_DeploymentModeServerMode(self):
        self.vxoaDeploymentModeTemp()
