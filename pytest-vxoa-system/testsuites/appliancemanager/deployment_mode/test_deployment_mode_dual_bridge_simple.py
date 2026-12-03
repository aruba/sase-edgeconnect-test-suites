import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_dual_bridge_simple
]
class TestDeploymentModeDualBridgeSimple(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-148: Verify mode: Dual bridge
    author: rwei
    """
    def init(self):
        self.reboot = True
        self.mode = self.dep.el['button def_bridge']
        
        lanif2 = 'lan1'
        wanif2 = 'wan1'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = ''
        lanlb2 = self.genLLB()
        wanlb2 = self.genWLB()
        fw2 = 'Allow All'
        nat2 = False
        
        self.new_conf = [[self.old_rest[0][0]],[[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]]]
        
    def test_DeploymentModeDualBridgeSimple(self):
        self.vxoaDeploymentModeTemp()
