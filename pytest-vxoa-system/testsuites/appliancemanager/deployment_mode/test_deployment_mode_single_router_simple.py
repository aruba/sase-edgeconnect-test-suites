import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_single_router_simple
]
class TestDeploymentModeSingleRouterSimple(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-161: Verify mode: Legacy single router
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
        self.new_conf = [[],[[wanif1,ipmask1,vlan1,nh1,wanlb1,fw1,nat1]]]
        
    def test_DeploymentModeSingleRouterSimple(self):
        self.vxoaDeploymentModeTemp()
