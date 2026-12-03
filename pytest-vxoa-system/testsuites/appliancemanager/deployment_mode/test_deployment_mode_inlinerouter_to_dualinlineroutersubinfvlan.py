import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_inlinerouter_to_dualinlineroutersubinfvlan
]
class TestDeploymentModeInlineRouterToDualInlineRouterSubinfVlan(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1142: Inline Router -> Dual inline Router with VLANs and sub-interfaces
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode1 = self.dep.el['button def_router']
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
        self.new_conf1 = [[[lanif1,ipmask1,vlan1,nh1,lanlb1]],[[wanif2,ipmask2,vlan2,nh2,wanlb2,fw2,nat2]]]
        
        self.mode2 = self.dep.el['button def_router']
        lanif3 = 'lan0'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = ''
        lanlb3 = self.genLLB()
        wanif4= 'wan0'
        ipmask4, nh4 = self.genIPNH()
        vlan4 = ''
        wanlb4 = self.genWLB()
        fw4 = 'Allow All'
        nat4 = False
        lanif5 = 'lan1'
        ipmask5, nh5 = self.genIPNH()
        vlan5 = ''
        lanlb5 = self.genLLB()
        wanif6= 'wan1'
        ipmask6, nh6 = self.genIPNH()
        vlan6 = ''
        wanlb6 = self.genWLB()
        fw6 = 'Allow All'
        nat6 = False
        lanif7 = 'lan1'
        ipmask7, nh7 = self.genIPNH()
        vlan7 = str(random.randint(1000,2000))
        lanlb7 = self.genLLB()
        wanif8= 'wan1'
        ipmask8, nh8 = self.genIPNH()
        vlan8 = str(random.randint(3000,4000))
        wanlb8 = self.genWLB()
        fw8 = 'Allow All'
        nat8 = False
        self.new_conf2 = [[[lanif1,ipmask1,vlan1,nh1,lanlb1],
                           [lanif3,ipmask3,vlan3,nh3,lanlb3],
                           [lanif5,ipmask5,vlan5,nh5,lanlb5],
                           [lanif7,ipmask7,vlan7,nh7,lanlb7]],
                          [[wanif2,ipmask2,vlan2,nh2,wanlb2,fw2,nat2],
                           #[wanif4,ipmask4,vlan4,nh4,wanlb4,fw4,nat4],
                           [wanif6,ipmask6,vlan6,nh6,wanlb6,fw6,nat6],
                           [wanif8,ipmask8,vlan8,nh8,wanlb8,fw8,nat8]]]
        
    def vxoaDeploymentModeTemp(self):
        self.step.genStep("Get original deployment configuration")
        self.old_rest_dict = applianceGet(RestURL.DEPLOYMENT)
        self.old_rest = self.dep.parseBridgeRest(self.old_rest_dict)
        self.wan_labels = self.dep.parseWANLabels(self.old_rest_dict)
        self.lan_labels = self.dep.parseLANLabels(self.old_rest_dict)
        self.init()
        self.configAndVerify(self.mode1, self.new_conf1)
        self.reboot = False
        self.configAndVerify(self.mode2, self.new_conf2)
        self.reboot = True
        self.configAndVerify(self.dep.el['button def_bridge'], self.old_rest)
        
    def test_DeploymentModeInlineRouterToDualInlineRouterSubinfVlan(self):
        self.vxoaDeploymentModeTemp()
