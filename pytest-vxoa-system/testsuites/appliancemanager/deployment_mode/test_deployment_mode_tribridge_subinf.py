import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_tribridge_subinf
]
class TestDeploymentModeTriBridgeSubinf(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1184:Single Bridge -> Tri Bridge with sub-interfaces (lan0,lan1,lan2+wan0,wan1,wan2)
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
        lanif3 = 'lan0'
        wanif3 = 'wan0'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = ''
        lanlb3 = self.genLLB()
        wanlb3 = self.genWLB()
        fw3 = 'Allow All'
        nat3 = False
        lanif4 = 'lan1'
        wanif4 = 'wan1'
        ipmask4, nh4 = self.genIPNH()
        vlan4 = ''
        lanlb4 = self.genLLB()
        wanlb4 = self.genWLB()
        fw4 = 'Allow All'
        nat4 = False
        lanif5 = 'lan2'
        wanif5 = 'wan2'
        ipmask5, nh5 = self.genIPNH()
        vlan5 = ''
        lanlb5 = self.genLLB()
        wanlb5 = self.genWLB()
        fw5 = 'Allow All'
        nat5 = False
        self.new_conf = [[self.old_rest[0][0],[lanif3,lanlb3,ipmask3,vlan3,wanlb3,fw3,nat3,wanif3,nh3]],
                         [[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1],[lanif4,lanlb4,ipmask4,vlan4,wanlb4,fw4,nat4,wanif4,nh4]],
                         [[lanif2,lanlb2,ipmask2,vlan2,wanlb2,fw2,nat2,wanif2,nh2],[lanif5,lanlb5,ipmask5,vlan5,wanlb5,fw5,nat5,wanif5,nh5]]]
        
    def test_DeploymentModeTriBridgeSubinf(self):
        self.vxoaDeploymentModeTemp()
