import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_singlebridgesubinf_to_dualbridgesimple
]
class TestDeploymentModeSingleBridgeSubinfToDualBridgeSimple(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1134: Single Bridge with Sub-interfaces -> Dual Bridge
    author: rwei
    """
    def init(self):
        self.reboot = False
        
        self.mode1 = self.dep.el['button def_bridge']
        lanif1 = 'lan0'
        wanif1 = 'wan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        lanlb1 = self.genLLB()
        wanlb1 = self.genWLB()
        fw1 = 'Allow All'
        nat1 = False
        self.new_conf1 = [[self.old_rest[0][0],[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]]]
        
        self.mode2 = self.dep.el['button def_bridge']
        lanif1 = 'lan1'
        wanif1 = 'wan1'
        self.new_conf2 = [[self.old_rest[0][0]],[[lanif1,lanlb1,ipmask1,vlan1,wanlb1,fw1,nat1,wanif1,nh1]]]
        
    def vxoaDeploymentModeTemp(self):
        self.step.genStep("Get original deployment configuration")
        self.old_rest_dict = applianceGet(RestURL.DEPLOYMENT)
        self.old_rest = self.dep.parseBridgeRest(self.old_rest_dict)
        self.wan_labels = self.dep.parseWANLabels(self.old_rest_dict)
        self.lan_labels = self.dep.parseLANLabels(self.old_rest_dict)
        self.init()
        self.configAndVerify(self.mode1, self.new_conf1)
        self.reboot = True
        self.configAndVerify(self.mode2, self.new_conf2)
        self.configAndVerify(self.dep.el['button def_bridge'], self.old_rest)
        
    def test_DeploymentModeSingleBridgeSubinfToDualBridgeSimple(self):
        self.vxoaDeploymentModeTemp()
