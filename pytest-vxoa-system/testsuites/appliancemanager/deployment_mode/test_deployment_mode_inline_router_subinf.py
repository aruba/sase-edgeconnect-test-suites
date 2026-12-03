import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_inline_router_subinf
]
class TestDeploymentModeInlineRouterSubinf(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-712: Verify mode: Inline router + sub-interfaces
    author: rwei
    """
    def init(self):
        self.reboot = True
        self.mode = self.dep.el['button def_router']
        lanif1 = lanif2 = lanif3 = lanif4 = 'lan0'
        vlan1 = vlan2 = vlan3 = vlan4 = ''
        lanlb1 = self.genLLB()
        lanlb2 = self.genLLB()
        lanlb3 = self.genLLB()
        lanlb4 = self.genLLB()
        ipmask1, nh1 = self.genIPNH()
        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ipmask2 = "%s.10/24" % prefix1
        nh2 = "%s.1" % prefix1
        ipmask3 = "%s.20/24" % prefix1
        nh3 = "%s.1" % prefix1
        ipmask4 = "%s.30/24" % prefix1
        nh4 = "%s.2" % prefix1
        wanif5 = wanif6 = wanif7 = wanif8 = 'wan0'
        vlan5 = vlan6 = vlan7 = vlan8 = ''
        fw5 = fw6 = fw7 = fw8 = 'Allow All'
        nat5 = nat6 = nat7 = nat8 = False
        wanlb5 = self.genWLB()
        wanlb6 = self.genWLB()
        wanlb7 = self.genWLB()
        wanlb8 = self.genWLB()
        ipmask5, nh5 = self.genIPNH()
        prefix2 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ipmask6 = "%s.10/24" % prefix2
        nh6 = "%s.1" % prefix2
        ipmask7 = "%s.20/24" % prefix2
        nh7 = "%s.1" % prefix2
        ipmask8 = "%s.30/24" % prefix2
        nh8 = "%s.2" % prefix2
        self.new_conf = [[[lanif1,ipmask1,vlan1,nh1,lanlb1],
                          [lanif2,ipmask2,vlan2,nh2,lanlb2],
                          [lanif3,ipmask3,vlan3,nh3,lanlb3],
                          [lanif4,ipmask4,vlan4,nh4,lanlb4]],
                         [[wanif5,ipmask5,vlan5,nh5,wanlb5,fw5,nat5],
                          [wanif6,ipmask6,vlan6,nh6,wanlb6,fw6,nat6],
                          [wanif7,ipmask7,vlan7,nh7,wanlb7,fw7,nat7],
                          [wanif8,ipmask8,vlan8,nh8,wanlb8,fw8,nat8]]]
        
    def test_DeploymentModeInlineRouterSubinf(self):
        self.vxoaDeploymentModeTemp()
