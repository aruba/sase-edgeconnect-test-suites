import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgacls,
    pytest.mark.TestTGACLsRenameUsed
]
class TestTGACLsRenamedUsed(unittest.TestCase):
    """
    Verify user can not rename an ACL used by policy
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
    def test_TGACLsRenamedUsed(self):
        tg = self.tg
        els = tg.be.el['gms_template_acls']
        self.tgels = tgels = tg.be.el['gms_templates']
        tg.tb(index=els['table hdr_prio'])
        temp = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group '%s'" % temp)
        tg.addTempGroup(temp)
        
        self.step.genStep("Switch to '%s' template" % tgels["link tn_acls"])
        tg.switchTemplate(tgels["link tn_acls"])
        
        for policy in [tgels['link tn_route_policies'], tgels['link tn_opt_policies'], tgels['link tn_qos_policies']]:
            self.step.genStep('Add an ACL and click Save')
            name = genRandomChar('alphabet', 8)
            tg.be.button(ui_name=els['button add_acl']).click(2)
            tg.be.inputbox(ui_name=els['inputbox acl_name'], ignore_hidden=True).set(name)
            tg.be.button(ui_name=els['button add']).click(2)
            tg.be.button(ui_name=tgels['button save']).click(3)
            self.step.genStep('Switch to "%s" template and add a rule which select the ACL just created, then click Save' % policy)
            tg.switchTemplate(policy)
            tg.be.button(ui_name=els['button add_rule']).click()
            tg.tb.set(value={els['table hdr_match_criteria']: 'ACL %s' % name})
            tg.be.button(ui_name=tgels['button save']).click(3)
            self.step.genStep('Switch back to ACLs template, select the ACL just created and click "Rename ACL" button')
            tg.switchTemplate(tgels["link tn_acls"])
            tg.be.select(section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).set(name)
            tg.be.button(ui_name=els['button rename_acl']).click(2)
            self.step.genStep('Verify a prompt "%s" is displayed' % els['text cannot_rename'])
            assert_true(tg.be.text(ui_name=els['text cannot_rename'], section=els['section alert']).is_displayed())
            self.step.genStep('Click "Close" to close the prompt dialog')
            tg.be.button(ui_name=els['button close']).click()
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
