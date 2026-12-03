import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_inlinerouter_to_dualinlineroutershaping
]
class TestDeploymentModeInlineRouterToDualInlineRouterShaping(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1141: Inline Router -> Dual Inline Router (Inbound & Outbound shaping)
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
        lanif3 = 'lan1'
        ipmask3, nh3 = self.genIPNH()
        vlan3 = ''
        lanlb3 = self.genLLB()
        wanif4= 'wan1'
        ipmask4, nh4 = self.genIPNH()
        vlan4 = ''
        wanlb4 = self.genWLB()
        fw4 = 'Allow All'
        nat4 = False
        self.new_conf2 = [[[lanif1,ipmask1,vlan1,nh1,lanlb1],[lanif3,ipmask3,vlan3,nh3,lanlb3]],
                          [[wanif2,ipmask2,vlan2,nh2,wanlb2,fw2,nat2],[wanif4,ipmask4,vlan4,nh4,wanlb4,fw4,nat4]]]
        self.shaping = False
        
    def extraConfig(self):
        if self.shaping:
            self.step.genStep("Enable Inbound Shaping")
            self.dep.be.checkbox(ui_name=self.dep.el['checkbox inbound_shaper'], section=self.dep.be.icon(attr=self.dep.el['icon inf_container'],ignore_hidden=True).xpath).set(True)
            self.dep.be.inputbox(ui_name=self.dep.el['inputbox total_inbound'], section=self.dep.be.icon(attr=self.dep.el['icon inf_container'],ignore_hidden=True).xpath, num=2).set('4000')
            self.conf_shapers = [[random.randint(1,1000),random.randint(1,1000)],[random.randint(1,1000),random.randint(1,1000)]]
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
        self.reboot = False
        self.configAndVerify(self.mode2, self.new_conf2)
        self.shaping = False
        self.reboot = True
        self.configAndVerify(self.dep.el['button def_bridge'], self.old_rest)
        
    def test_DeploymentModeInlineRouterToDualInlineRouterShaping(self):
        self.vxoaDeploymentModeTemp()
