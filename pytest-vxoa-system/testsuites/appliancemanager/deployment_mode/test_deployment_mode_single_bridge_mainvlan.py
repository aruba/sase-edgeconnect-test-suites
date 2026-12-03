import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_single_bridge_mainvlan
]
class TestDeploymentModeSingleBridgeMainVlan(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-156: Verify mode: VLAN as the single bridge
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode = self.dep.el['button def_bridge']
        lanif1 = 'lan0'
        wanif1 = 'wan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = str(random.randint(1,4094))
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        
        self.new_conf = [[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]]]
        
    def test_DeploymentModeSingleBridgeMainVlan(self):
        self.vxoaDeploymentModeTemp()
