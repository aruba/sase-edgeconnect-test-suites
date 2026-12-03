import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_single_router_to_inline_router
]
class TestDeploymentModeSingleRouterToInlineRouter(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-874: Verify mode: Simple single bridge -> single router -> inline router -> Simple single bridge
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode1 = self.dep.el['button def_router']
        wanif1 = 'wan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        self.new_conf1 = [[],[[wanif1,ipmask1,vlan1,nh1,wanlb1,fw1,nat1]]]
        
        self.mode2 = self.dep.el['button def_router']
        lanif2 = 'lan0'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = ''
        lanlb2 = self.genLLB()
        self.new_conf2 = [[[lanif2,ipmask2,vlan2,nh2,lanlb2]],[[wanif1,ipmask1,vlan1,nh1,wanlb1,fw1,nat1]]]
        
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
        
    def test_DeploymentModeSingleRouterToInlineRouter(self):
        self.vxoaDeploymentModeTemp()
