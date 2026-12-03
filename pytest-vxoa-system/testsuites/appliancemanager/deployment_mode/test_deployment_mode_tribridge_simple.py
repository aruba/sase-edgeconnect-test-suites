import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_tribridge_simple
]
class TestDeploymentModeTriBridgeSimple(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1183:Single Bridge -> Tri Bridge (lan0,lan1,lan2+wan0,wan1,wan2)
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode = self.dep.el['button def_bridge']
        lanif1 = 'lan1'
        wanif1 = 'wan1'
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
        self.new_conf = [[self.old_rest[0][0]],
                         [[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]],
                         [[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2]]]
        
    def test_DeploymentModeTriBridgeSimple(self):
        self.vxoaDeploymentModeTemp()
