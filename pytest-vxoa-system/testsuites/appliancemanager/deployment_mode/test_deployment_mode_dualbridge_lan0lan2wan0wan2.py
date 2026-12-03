import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_dualbridge_lan0lan2wan0wan2
]
class TestDeploymentModeDualBridgeLan0Lan2Wan0Wan2(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1177:Single Bridge -> Dual Bridge (lan0,lan2+wan0,wan2)
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode = self.dep.el['button def_bridge']
        lanif1 = 'lan2'
        wanif1 = 'wan2'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        self.new_conf = [[self.old_rest[0][0]],[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]]]
        
    def test_DeploymentModeDualBridgeLan0Lan2Wan0Wan2(self):
        self.vxoaDeploymentModeTemp()
