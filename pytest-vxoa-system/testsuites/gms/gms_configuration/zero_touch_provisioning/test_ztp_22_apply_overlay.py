import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_22_apply_overlay
]
class TestZTPApplyOverlay(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28443 Zero Touch Provisioning_Applying default overlay to appliance
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        self.appliance = ApMgmGlobals.getApplianceByIndex('B')
        lan_ipmask = self.params['vxb-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxb-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth2']
        self.wan_label = random.choice(self.gms_wan_labels)
        self.lan_label = random.choice(self.gms_lan_labels)
        self.cfg_deployment = [[['lan0',lan_ipmask,'','',self.lan_label]],[['wan0','','','',self.wan_label,'Allow All',False]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','',self.lan_label]],[['wan0',wan_ipmask,'',wan_nexthop,self.wan_label,'Allow All',False]]]
        
    def configExtra(self):
        self.step.genStep('Configure the new overlay and save')
        report = BusinessIntentOverlaysTab()
        self.menu.open(report.menu_nav[0], report.menu_nav[1])
        report.be.link(ui_name=report.el['link def_add_name'], section=report.el['text def_overly_name']).click()
        self.olname = genRandomChar(str_type="alphabet",length=8)
        report.be.inputbox(ui_name=report.el['inputbox overlay_name'], section=report.el['text text_create_overlay']).set(self.olname)
        report.be.button(ui_name=report.el['button add_overlay_name'], section=report.el['text text_create_overlay']).click(1)
        report.waitWaitingDialogInvisiable()
        time.sleep(5)
        report.be.select(ui_name=report.el['select def_match_traffic'], section=report.el['text def_match_traffic']).set('LAN Port')
        report.be.inputbox(ui_name=report.el['inputbox def_match_traffic'], section=report.el['text def_match_traffic']).click()
        report.be.inputbox(ui_name=report.el['inputbox def_match_traffic'], section=report.el['text def_match_traffic']).set(self.lan_label)
        report.be.text(ui_name=report.el['text def_mesh'], section=report.el['text def_topology'],axes="preceding-sibling",ignore_hidden=True).click()
        report.be.checkbox(ui_name=self.wan_label, section=report.el['text def_primary'],num=1).set(True)
        report.be.button(ui_name=report.el['button def_save'], section=report.el['text def_title']).click(1)
        report.waitWaitingDialogInvisiable()
        
    def configurationWizardOverlay(self):
        self.step.genStep('Configuration Wizard Overlay and Template')
        self.cw.be.checkbox(ui_name=self.olname, section=self.cw_section).set(True)
        self.cw.be.checkbox(ui_name=self.cw.el_overlay['checkbox def_default'], section=self.cw_section).set(False)
        self.cw.be.link(ui_name=self.cw.el_overlay['link apply'],section=self.cw_section).click(3)
        
    def verifyExtra(self):
        self.step.genStep('Verify Overlay')
        gms_overlay = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        app_overlay = applianceGetBySp(RestURL.OVERLAYS_CONFIG, self.appliance)
        self.step.genInfo('Expected overlay: %s Actual overlay: %s' % (gms_overlay, app_overlay))
        for key in list(gms_overlay[0].keys()):
            if key not in ['tunnelUsagePolicy','internetPolicy','brownoutThresholds','toStringData']:
                assert_equal(gms_overlay[0][key], app_overlay[0][key])
        
    def test_ZTPApplyOverlay(self):
        self.gmsZeroTouchProvisioning()
