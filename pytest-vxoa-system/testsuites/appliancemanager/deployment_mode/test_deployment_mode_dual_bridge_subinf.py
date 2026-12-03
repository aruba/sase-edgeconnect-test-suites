import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_dual_bridge_subinf
]
class TestDeploymentModeDualBridgeSubInf(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-139: Verify mode: Dual bridge + Sub interfaces
    author: rwei
    """
    def init(self):
        self.reboot = True
        self.mode = self.dep.el['button def_bridge']
        
        lanif1 = 'lan0'
        wanif1 = 'wan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        
        lanif2 = 'lan1'
        wanif2 = 'wan1'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = ''
        lanlb2 = self.genLLB()
        wanlb2 = self.genWLB()
        fw2 = 'Allow All'
        nat2 = False
        
        lanif3 = 'lan1'
        wanif3 = 'wan1'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = ''
        lanlb3 = self.genLLB()
        wanlb3 = self.genWLB()
        fw3 = 'Allow All'
        nat3 = False
        
        self.new_conf = [[self.old_rest[0][0],[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]],
                         [[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2],[lanif3,lanlb3,ipmask3,vlan3,wanlb3,fw3,nat3,wanif3,nh3]]]
        
    def test_DeploymentModeDualBridgeSubInf(self):
        self.vxoaDeploymentModeTemp()
