import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.deployment_mode,
    pytest.mark.test_deployment_mode_dualbridge_to_dualinlineroutershaping
]
class TestDeploymentModeDualBridgeToDualInlineRouterShaping(VxoaDeploymentModeTemp, unittest.TestCase):
    """
    sel-1139: Dual Bridge -> Dual Inline Router mode (with Inbound Shaping)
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
        vlan3 = ''
        lanlb3 = self.genLLB()
        wanif4 = 'wan0'
        ipmask4, nh4 = self.genIPNH()
        vlan4 = ''
        wanlb4 = self.genWLB()
        fw4 = 'Allow All'
        nat4 = False
        self.new_conf2 = [[[lanif2,ipmask2,vlan2,nh2,lanlb2],[lanif3,ipmask3,vlan3,nh3,lanlb3]],
                          [[wanif4,ipmask4,vlan4,nh4,wanlb4,fw4,nat4],[wanif1,ipmask1,vlan1,nh1,wanlb1,fw1,nat1]]]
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
        self.old_rest_dict['sysConfig']['maxInBW'] = 4000
        self.old_rest = self.dep.parseBridgeRest(self.old_rest_dict)
        self.wan_labels = self.dep.parseWANLabels(self.old_rest_dict)
        self.lan_labels = self.dep.parseLANLabels(self.old_rest_dict)
        self.init()
        self.configAndVerify(self.mode1, self.new_conf1)
        self.shaping = True
        self.configAndVerify(self.mode2, self.new_conf2)
        self.shaping = False
        self.configAndVerify(self.dep.el['button def_bridge'], self.old_rest)
        
    def test_DeploymentModeDualBridgeToDualInlineRouterShaping(self):
        self.vxoaDeploymentModeTemp()
