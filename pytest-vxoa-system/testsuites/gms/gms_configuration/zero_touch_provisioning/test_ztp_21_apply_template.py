import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.zero_touch_provisioning,
    pytest.mark.test_ztp_21_apply_template
]
class TestZTPApplyTemplate(GmsZeroTouchProvisioningTemp,unittest.TestCase):
    """
    VXOA-28447 Zero Touch Provisioning_Applying default template groups to appliance
    author: rwei
    """
    def init(self):
        self.mode = self.dp.el['button router']
        lan_ipmask = self.params['vxa-lan0-ip'] + '/24'
        wan_ipmask = self.params['vxa-wan0-ip'] + '/26'
        wan_nexthop = self.params['wanem-eth1']
        self.cfg_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0','','','','None','Allow All',False]]]
        self.exp_deployment = [[['lan0',lan_ipmask,'','','None']],[['wan0',wan_ipmask,'',wan_nexthop,'None','Allow All',False]]]
        
    def configurationWizardOverlay(self):
        self.step.genStep('Configuration Wizard Overlay and Template')
        self.cw.be.checkbox(ui_name=self.cw.el_overlay['checkbox def_default'], section=self.cw_section).set(True)
        self.cw.be.link(ui_name=self.cw.el_overlay['link apply'],section=self.cw_section).click(3)
        
    def verifyExtra(self):
        self.step.genStep('Verify ACLs')
        acltab = ACLSTab()
        actual_acl = acltab.parseRest(applianceGetBySp(RestURL.ACLS, self.appliance))
        expect_acl = []
        rest_tg = getGmsRestSession(GmsRestURL.TEMPLATE_TEMPLATEGROUPS)[0]['templates']
        rest_acl = [x for x in rest_tg if x['name']=='acls'][0]['value']['data']
        for map_name in list(rest_acl.keys()):
            for rule in list(rest_acl[map_name]['entry'].keys()):
                desc = acltab.parseMatchCriteria(rest_acl[map_name]['entry'][rule])
                permit = 'permit' if rest_acl[map_name]['entry'][rule]['permit'] else 'deny'
                expect_acl.append([map_name, rule, desc, permit, rest_acl[map_name]['entry'][rule]['comment']])
        self.step.genInfo('Expected acls: %s Actual acls: %s' % (expect_acl, actual_acl))
        assert_true(assertRecordsEqual(expect_acl, actual_acl))
        
    def test_ZTPApplyTemplate(self):
        self.gmsZeroTouchProvisioning()
