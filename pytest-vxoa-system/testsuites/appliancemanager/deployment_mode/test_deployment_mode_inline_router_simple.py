import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_inline_router_simple
]
class TestDeploymentModeInlineRouterSimple(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-711: Verify mode: Simple Inline router
    author: rwei
    """
    def init(self):
        self.reboot = True
        self.mode = self.dep.el['button def_router']
        lanif1 = 'lan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        lanlb1 = self.genLLB()
        wanif2= 'wan0'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = ''
        wanlb2 = self.genWLB()
        fw2 = 'Allow All'
        nat2 = False
        self.new_conf = [[[lanif1,ipmask1,vlan1,nh1,lanlb1]],[[wanif2,ipmask2,vlan2,nh2,wanlb2,fw2,nat2]]]
        
    def test_DeploymentModeInlineRouterSimple(self):
        self.vxoaDeploymentModeTemp()
