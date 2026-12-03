import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_single_router_subinf
]
class TestDeploymentModeSingleRouterSubinf(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-707: Verify mode: Legacy single router + Sub-interface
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
        prefix = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        wanif2 = 'wan0'
        ipmask2 = "%s.10/24" % prefix
        nh2 = "%s.1" % prefix
        vlan2 = ''
        wanlb2 = self.genWLB()
        fw2 = 'Allow All'
        nat2 = False
        wanif3 = 'wan0'
        ipmask3 = "%s.20/24" % prefix
        nh3 = "%s.1" % prefix
        vlan3 = ''
        wanlb3 = self.genWLB()
        fw3 = 'Allow All'
        nat3 = False
        wanif4 = 'wan0'
        ipmask4 = "%s.30/24" % prefix
        nh4 = "%s.2" % prefix
        vlan4 = ''
        wanlb4 = self.genWLB()
        fw4 = 'Allow All'
        nat4 = False
        self.new_conf = [[],[[wanif1,ipmask1,vlan1,nh1,wanlb1,fw1,nat1],
                             [wanif2,ipmask2,vlan2,nh2,wanlb2,fw2,nat2],
                             [wanif3,ipmask3,vlan3,nh3,wanlb3,fw3,nat3],
                             [wanif4,ipmask4,vlan4,nh4,wanlb4,fw4,nat4]]]
        
    def test_DeploymentModeSingleRouterSubinf(self):
        self.vxoaDeploymentModeTemp()
