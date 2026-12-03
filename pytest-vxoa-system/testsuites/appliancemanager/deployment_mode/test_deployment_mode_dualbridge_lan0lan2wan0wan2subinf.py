import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_dualbridge_lan0lan2wan0wan2subinf
]
class TestDeploymentModeDualBridgeLan0Lan2Wan0Wan2Subinf(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1178:Single Bridge -> Dual Bridge with sub-interfaces (lan0,lan2+wan0,wan2)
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
        lanif2 = 'lan2'
        wanif2 = 'wan2'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = ''
        lanlb2 = self.genLLB()
        wanlb2 = self.genWLB()
        fw2 = 'Allow All'
        nat2 = False
        lanif3 = 'lan2'
        wanif3 = 'wan2'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = ''
        lanlb3 = self.genLLB()
        wanlb3 = self.genWLB()
        fw3 = 'Allow All'
        nat3 = False
        self.new_conf = [[self.old_rest[0][0],[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]],
                         [[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2],[lanif3,lanlb3,ipmask3,vlan3,wanlb3,fw3,nat3,wanif3,nh3]]]
        
    def test_DeploymentModeDualBridgeLan0Lan2Wan0Wan2Subinf(self):
        self.vxoaDeploymentModeTemp()
