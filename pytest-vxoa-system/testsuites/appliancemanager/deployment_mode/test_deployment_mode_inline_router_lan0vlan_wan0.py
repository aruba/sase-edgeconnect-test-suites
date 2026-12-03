import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_inline_router_lan0vlan_wan0
]
class TestDeploymentModeInlineRouterLan0VlanWan0(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-716: Verify mode: Inline router wan0(WAN) + lan0, lan0 vlan(LAN)
    author: rwei
    """
    def init(self):
        self.reboot = True
        self.mode = self.dep.el['button def_router']
        lanif1 = 'lan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        lanlb1 = self.genLLB()
        lanif2 = 'lan0'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = str(random.randint(1,4094))
        lanlb2 = self.genLLB()
        wanif3 = 'wan0'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = ''
        wanlb3 = self.genWLB()
        fw3 = 'Allow All'
        nat3 = False
        self.new_conf = [[[lanif1,ipmask1,vlan1,nh1,lanlb1],[lanif2,ipmask2,vlan2,nh2,lanlb2]],
                         [[wanif3,ipmask3,vlan3,nh3,wanlb3,fw3,nat3]]]
        
    def test_DeploymentModeInlineRouterLan0VlanWan0(self):
        self.vxoaDeploymentModeTemp()
