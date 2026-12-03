import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgacls,
    pytest.mark.TestTGACLsOprRules
]
class TestTGACLsOprRules(unittest.TestCase):
    """
    Verify user can add/delete/update rules in ACL
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
    def test_TGACLsOprRules(self):
        tg = self.tg
        els = tg.be.el['gms_template_acls']
        self.tgels = tgels = tg.be.el['gms_templates']
        tg.tb(index=els['table hdr_prio'])
        temp = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group '%s'" % temp)
        tg.addTempGroup(temp)
        
        self.step.genStep("Switch to '%s' template" % tgels["link tn_acls"])
        tg.switchTemplate(tgels["link tn_acls"])
        
        self.step.genStep('Click Add Rule to add several rules and click Save')
        mc1 = 'Source IP/Subnet %s/32,  Dest IP/Subnet %s/32' % (genIpAddr()[0], genIpAddr()[0])
        prio1 = str(random.randint(1,65534))
        pmt1 = 'permit'
        cmmt1 = genRandomChar("alphabet", 8)
        tg.be.button(ui_name=els['button add_rule']).click()
        tg.tb.set(value={els['table hdr_match_criteria']: mc1, els['table hdr_prio']: prio1, els['table hdr_comment']: cmmt1, els['table hdr_permit']: pmt1})
        tg.be.button(ui_name=tgels['button save']).click()
        tg.waitWaitingDialogInvisiable()
        assert_equal(tg.tb.data('', False), [[prio1, mc1, pmt1, cmmt1]])
        
        self.step.genStep('Verify the rule can be updated successfully')
        mc2 = 'Source IP/Subnet %s/32,  Dest IP/Subnet %s/32' % (genIpAddr()[0], genIpAddr()[0])
        prio2 = str(random.randint(1,65534))
        pmt2 = 'deny'
        cmmt2 = genRandomChar("alphabet", 8)
        tg.tb.set(row=1,value={els['table hdr_match_criteria']: mc2, els['table hdr_prio']: prio2, els['table hdr_comment']: cmmt2, els['table hdr_permit']: pmt2})
        tg.be.button(ui_name=tgels['button save']).click()
        tg.waitWaitingDialogInvisiable()
        assert_equal(tg.tb.data('', False), [[prio2, mc2, pmt2, cmmt2]])
        
        self.step.genStep('Delete all the rules')
        tg.tb.delete()
        tg.be.button(ui_name=tgels['button save']).click()
        tg.waitWaitingDialogInvisiable()
        assert_false(tg.tb.data('', False))
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
