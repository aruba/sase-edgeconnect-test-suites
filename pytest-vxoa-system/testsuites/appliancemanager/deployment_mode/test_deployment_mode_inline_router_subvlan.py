import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_inline_router_subvlan
]
class TestDeploymentModeInlineRouterSubVlan(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-713: Verify mode: Inline router + VLANs
    author: rwei
    """
    def init(self):
        self.reboot = True
        self.mode = self.dep.el['button def_router']
        self.mode2 = self.dep.el['button def_router']
        lanif1 = 'lan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        lanlb1 = self.genLLB()
        lanif2 = 'lan0'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = str(random.randint(1000,2000))
        lanlb2 = self.genLLB()
        wanif3 = 'wan0'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = ''
        wanlb3 = self.genWLB()
        fw3 = 'Allow All'
        nat3 = False
        wanif4 = 'wan0'
        ipmask4, nh4 = self.genIPNH()
        vlan4 = str(random.randint(3000,4000))
        wanlb4 = self.genWLB()
        fw4 = 'Allow All'
        nat4 = False
        self.new_conf = [[[lanif1,ipmask1,vlan1,nh1,lanlb1],[lanif2,ipmask2,vlan2,nh2,lanlb2]],
                          [[wanif3,ipmask3,vlan3,nh3,wanlb3,fw3,nat3],[wanif4,ipmask4,vlan4,nh4,wanlb4,fw4,nat4]]]
        
    def test_DeploymentModeInlineRouterSubVlan(self):
        self.vxoaDeploymentModeTemp()
