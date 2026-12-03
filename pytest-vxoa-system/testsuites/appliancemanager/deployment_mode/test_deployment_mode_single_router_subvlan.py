import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_single_router_subvlan
]
class TestDeploymentModeSingleRouterSubVlan(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-708: Verify mode: Legacy single router + VLAN
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode = self.dep.el['button def_router']
        wanif1 = 'wan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        wanif2 = 'wan0'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = str(random.randint(1,4094))
        wanlb2 = self.genWLB()
        fw2 = 'Allow All'
        nat2 = False
        self.new_conf = [[],[[wanif1,ipmask1,vlan1,nh1,wanlb1,fw1,nat1],
                             [wanif2,ipmask2,vlan2,nh2,wanlb2,fw2,nat2]]]
        
    def test_DeploymentModeSingleRouterSubVlan(self):
        self.vxoaDeploymentModeTemp()
