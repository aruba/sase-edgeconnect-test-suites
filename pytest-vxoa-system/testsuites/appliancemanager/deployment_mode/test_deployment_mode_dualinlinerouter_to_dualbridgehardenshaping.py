import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_dualinlinerouter_to_dualbridgehardenshaping
]
class TestDeploymentModeDualInlineRouterToDualBridgeHardenShaping(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1143: Dual Inline Router -> Dual Bridge (Interface Hardening and Shaping)
    author: rwei
    """
    def init(self):
        self.reboot = True
        
        self.mode1 = self.dep.el['button def_router']
        lanif1 = 'lan0'
        ipmask1, nh1 = self.genIPNH()
        vlan1 = ''
        lanlb1 = self.genLLB()
        lanif2 = 'lan1'
        ipmask2, nh2 = self.genIPNH()
        vlan2 = ''
        lanlb2 = self.genLLB()
        wanif3 = 'wan0'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = ''
        wanlb3 = self.genWLB()
        fw3 = 'Allow All'
        nat3 = False
        wanif4 = 'wan1'
        ipmask4, nh4 = self.genIPNH()
        vlan4 = ''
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
        fw5 = 'Harden'
        nat5 = False
        lanif6 = 'lan1'
        wanif6 = 'wan1'
        ipmask6, nh6 = self.genIPNH()
        vlan6 = ''
        lanlb6 = self.genLLB()
        wanlb6 = self.genWLB()
        fw6 = 'Harden'
        nat6 = False
        self.new_conf2 = [[[lanif5,lanlb5,ipmask5,vlan5,wanlb5,fw5,nat5,wanif5,nh5]],
                          [[lanif6,lanlb6,ipmask6,vlan6,wanlb6,fw6,nat6,wanif6,nh6]]]
        self.shaping = False
        
    def extraConfig(self):
        if self.shaping:
            self.step.genStep("Enable Inbound Shaping")
            self.dep.be.checkbox(ui_name=self.dep.el['checkbox inbound_shaper'], section=self.dep.be.icon(attr=self.dep.el['icon inf_container'],ignore_hidden=True).xpath).set(True)
            self.dep.be.inputbox(ui_name=self.dep.el['inputbox total_inbound'], section=self.dep.be.icon(attr=self.dep.el['icon inf_container'],ignore_hidden=True).xpath, num=2).set('4000')
            self.conf_shapers = [[random.randint(1000,2000),random.randint(1000,2000)],[random.randint(1000,2000),random.randint(1000,2000)]]
            self.dep.configIfShaper(self.conf_shapers)
        else:
            self.step.genStep("Disable Inbound Shaping")
            self.dep.be.checkbox(ui_name=self.dep.el['checkbox inbound_shaper'], section=self.dep.be.icon(attr=self.dep.el['icon inf_container'],ignore_hidden=True).xpath).set(False)
        
    def extraVerify(self):
        self.step.genStep("Verify the Shaping")
        if self.shaping:
            assert_true(self.dep.be.checkbox(ui_name=self.dep.el['checkbox inbound_shaper'], section=self.dep.be.icon(attr=self.dep.el['icon inf_container'],ignore_hidden=True).xpath).value)
            act_shapers = self.dep.getIfShaper()
            self.step.genInfo("Shaper: exp: %s. act: %s" % (self.conf_shapers, act_shapers))
            assert_equal(self.conf_shapers, act_shapers)
        else:
            assert_false(self.dep.be.checkbox(ui_name=self.dep.el['checkbox inbound_shaper'], section=self.dep.be.icon(attr=self.dep.el['icon inf_container'],ignore_hidden=True).xpath).value)
        
    def vxoaDeploymentModeTemp(self):
        self.step.genStep("Get original deployment configuration")
        self.old_rest_dict = applianceGet(RestURL.DEPLOYMENT)
        self.old_rest = self.dep.parseBridgeRest(self.old_rest_dict)
        self.wan_labels = self.dep.parseWANLabels(self.old_rest_dict)
        self.lan_labels = self.dep.parseLANLabels(self.old_rest_dict)
        self.init()
        self.configAndVerify(self.mode1, self.new_conf1)
        self.shaping = True
        self.configAndVerify(self.mode2, self.new_conf2)
        self.shaping = False
        self.configAndVerify(self.dep.el['button def_bridge'], self.old_rest)
        
    def test_DeploymentModeDualInlineRouterToDualBridgeHardenShaping(self):
        self.vxoaDeploymentModeTemp()
