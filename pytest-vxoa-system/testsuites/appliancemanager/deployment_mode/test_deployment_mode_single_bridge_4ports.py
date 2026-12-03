import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_single_bridge_4ports,
    pytest.mark.skip()
]
class TestDeploymentModeSingleBridge4Ports(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-138: Verify mode: 4-legged single bridge
    author: rwei
    """
    def init(self):
        self.reboot = False
        self.mode = self.dep.el['button def_bridge']
        self.new_conf = self.old_rest
        self.config_4ports = True
        self.verify_4ports = True
        
    def extraConfig(self):
        self.step.genStep("Set '%s' as %s" % (self.dep.el['checkbox def_single_bridge'], self.config_4ports))
        self.dep.be.checkbox(ui_name=self.dep.el['checkbox def_single_bridge'], section=self.dep.be.icon(attr=self.dep.el['icon page_content']).xpath, axes="preceding-sibling").set(self.config_4ports)
        self.config_4ports = not self.config_4ports
        
    def extraVerify(self):
        self.step.genStep("Verify '%s' status" % self.dep.el['checkbox def_single_bridge'])
        status = self.dep.be.checkbox(ui_name=self.dep.el['checkbox def_single_bridge'], section=self.dep.be.icon(attr=self.dep.el['icon page_content']).xpath, axes="preceding-sibling").value
        assert_equal(status, self.verify_4ports)
        self.verify_4ports = not self.verify_4ports
        
    def test_DeploymentModeSingleBridge4Ports(self):
        self.vxoaDeploymentModeTemp()
