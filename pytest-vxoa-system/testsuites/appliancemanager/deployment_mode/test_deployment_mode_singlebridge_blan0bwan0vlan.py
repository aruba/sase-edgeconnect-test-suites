import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_singlebridge_blan0bwan0vlan,
    pytest.mark.skip()
]
class TestDeploymentModeSingleBridgeBLan0BWan0Vlan(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1176:Single Bridge -> Single Bridge with VLAN (blan0+bwan0)
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode = self.dep.el['button def_bridge']
        lanif1 = 'blan0'
        wanif1 = 'bwan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = str(random.randint(1,4094))
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        
        self.new_conf = [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]]]
        
    def test_DeploymentModeSingleBridgeBLan0BWan0Vlan(self):
        self.vxoaDeploymentModeTemp()
