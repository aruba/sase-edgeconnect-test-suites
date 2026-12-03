import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_dualinlineroutermainvlan_to_dualbridgesubinf
]
class TestDeploymentModeDualInlineRouterMainvlanToDualBridgeSubinf(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1144: Dual Inline Router with VLANs -> Dual Bridge with sub-interfaces
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode1 = self.dep.el['button def_router']
        lanif1 = 'lan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = str(random.randint(100,200))
        lanlb1 = self.genLLB()
        lanif2 = 'lan1'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = str(random.randint(300,400))
        lanlb2 = self.genLLB()
        wanif3 = 'wan0'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = str(random.randint(500,600))
        wanlb3 = self.genWLB()
        fw3 = 'Allow All'
        nat3 = False
        wanif4 = 'wan1'
        ipmask4, nh4 = self.genIPNH()
        vlan4 = str(random.randint(700,800))
        wanlb4 = self.genWLB()
        fw4 = 'Allow All'
        nat4 = False
        self.new_conf1 = [[[lanif1,ipmask1,vlan1,nh1,lanlb1],[lanif2,ipmask2,vlan2,nh2,lanlb2]],
                          [[wanif3,ipmask3,vlan3,nh3,wanlb3,fw3,nat3],[wanif4,ipmask4,vlan4,nh4,wanlb4,fw4,nat4]]]
        
        self.mode2 = self.dep.el['button def_bridge']
        lanif5 = 'lan0'
        wanif5 = 'wan0'
        ipmask5, nh5 = self.genIPNH()
        vlan5 = ''
        lanlb5 = self.genLLB()
        wanlb5 = self.genWLB()
        fw5 = 'Allow All'
        nat5 = False
        lanif6 = 'lan0'
        wanif6 = 'wan0'
        ipmask6, nh6 = self.genIPNH()
        vlan6 = ''
        lanlb6 = self.genLLB()
        wanlb6 = self.genWLB()
        fw6 = 'Allow All'
        nat6 = False
        lanif7 = 'lan1'
        wanif7 = 'wan1'
        ipmask7, nh7 = self.genIPNH()
        vlan7 = ''
        lanlb7 = self.genLLB()
        wanlb7 = self.genWLB()
        fw7 = 'Allow All'
        nat7 = False
        lanif8 = 'lan1'
        wanif8 = 'wan1'
        ipmask8, nh8 = self.genIPNH()
        vlan8 = ''
        lanlb8 = self.genLLB()
        wanlb8 = self.genWLB()
        fw8 = 'Allow All'
        nat8 = False
        self.new_conf2 = [[[lanif5,lanlb5,ipmask5,vlan5,wanlb5,fw5,nat5,wanif5,nh5],[lanif6,lanlb6,ipmask6,vlan6,wanlb6,fw6,nat6,wanif6,nh6]],
                          [[lanif7,lanlb7,ipmask7,vlan7,wanlb7,fw7,nat7,wanif7,nh7],[lanif8,lanlb8,ipmask8,vlan8,wanlb8,fw8,nat8,wanif8,nh8]]]
        
    def vxoaDeploymentModeTemp(self):
        self.step.genStep("Get original deployment configuration")
        self.old_rest_dict = applianceGet(RestURL.DEPLOYMENT)
        self.old_rest = self.dep.parseBridgeRest(self.old_rest_dict)
        self.wan_labels = self.dep.parseWANLabels(self.old_rest_dict)
        self.lan_labels = self.dep.parseLANLabels(self.old_rest_dict)
        self.init()
        self.configAndVerify(self.mode1, self.new_conf1)
        self.configAndVerify(self.mode2, self.new_conf2)
        self.configAndVerify(self.dep.el['button def_bridge'], self.old_rest)
        
    def test_DeploymentModeDualInlineRouterMainvlanToDualBridgeSubinf(self):
        self.vxoaDeploymentModeTemp()
