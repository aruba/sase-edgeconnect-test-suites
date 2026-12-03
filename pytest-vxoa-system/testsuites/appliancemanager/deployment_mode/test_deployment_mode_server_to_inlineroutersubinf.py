import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_server_to_inlineroutersubinf
]
class TestDeploymentModeServerToInlineRouterSubinf(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1145: Server -> Inline Router with Sub-interfaces
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode1 = self.dep.el['button def_server']
        label = self.genWLB()
        nat = False
        self.new_conf1 = [label, nat]
        
        self.mode2 = self.dep.el['button def_router']
        lanif1 = 'lan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        lanlb1 = self.genLLB()
        lanif2 = 'lan0'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = ''
        lanlb2 = self.genLLB()
        wanif3 = 'wan0'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = ''
        wanlb3 = self.genWLB()
        fw3 = 'Allow All'
        nat3 = False
        wanif4 = 'wan0'
        ipmask4, nh4 = self.genIPNH()
        vlan4 = ''
        wanlb4 = self.genWLB()
        fw4 = 'Allow All'
        nat4 = False
        self.new_conf2 = [[[lanif1,ipmask1,vlan1,nh1,lanlb1],[lanif2,ipmask2,vlan2,nh2,lanlb2]],
                          [[wanif3,ipmask3,vlan3,nh3,wanlb3,fw3,nat3],[wanif4,ipmask4,vlan4,nh4,wanlb4,fw4,nat4]]]
        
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
        
    def test_DeploymentModeServerToInlineRouterSubinf(self):
        self.vxoaDeploymentModeTemp()
