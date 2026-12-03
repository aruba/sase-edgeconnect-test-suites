import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_single_bridge_subvlan
]
class TestDeploymentModeSingleBridgeSubVlan(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-155: Verify mode: Single bridge + VLAN
    author: rwei
    """
    def init(self):
        self.reboot = False
        self.mode = self.dep.el['button def_bridge']
        lanif1 = 'lan0'
        wanif1 = 'wan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = str(random.randint(1,4094))
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        self.new_conf = [[self.old_rest[0][0],[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]]]
        
    def test_DeploymentModeSingleBridgeSubVlan(self):
        self.vxoaDeploymentModeTemp()
