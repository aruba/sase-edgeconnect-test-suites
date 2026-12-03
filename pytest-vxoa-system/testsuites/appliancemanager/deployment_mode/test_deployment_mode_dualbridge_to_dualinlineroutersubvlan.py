import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_dualbridge_to_dualinlineroutersubvlan
]
class TestDeploymentModeDualBridgeToDualInlineRouterSubvlan(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1140: Dual Bridge -> Dual Inline Router mode with VLANs
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode1 = self.dep.el['button def_bridge']
        lanif1 = 'lan1'
        wanif1 = 'wan1'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        
        self.new_conf1 = [[self.old_rest[0][0]],[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]]]
        
        self.mode2 = self.dep.el['button def_router']
        lanif2 = 'lan0'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = ''
        lanlb2 = self.genLLB()
        lanif3 = 'lan1'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = str(random.randint(1000,2000))
        lanlb3 = self.genLLB()
        wanif4 = 'wan0'
        ipmask4, nh4 = self.genIPNH()
        vlan4 = ''
        wanlb4 = self.genWLB()
        fw4 = 'Allow All'
        nat4 = False
        wanif5 = 'wan1'
        ipmask5, nh5 = self.genIPNH()
        vlan5 = str(random.randint(3000,4000))
        wanlb5 = self.genWLB()
        fw5 = 'Allow All'
        nat5 = False
        self.new_conf2 = [[[lanif2,ipmask2,vlan2,nh2,lanlb2],[lanif3,ipmask3,vlan3,nh3,lanlb3]],
                          [[wanif4,ipmask4,vlan4,nh4,wanlb4,fw4,nat4],[wanif1,ipmask1,vlan1,nh1,wanlb1,fw1,nat1],[wanif5,ipmask5,vlan5,nh5,wanlb5,fw5,nat5]]]
        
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
        
    def test_DeploymentModeDualBridgeToDualInlineRouterSubvlan(self):
        self.vxoaDeploymentModeTemp()
