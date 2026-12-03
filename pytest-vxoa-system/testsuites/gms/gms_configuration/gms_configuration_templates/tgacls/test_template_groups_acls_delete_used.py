import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgacls,
    pytest.mark.TestTGACLsDelUsed
]
class TestTGACLsDelUsed(unittest.TestCase):
    """
    Verify user can delete the ACL used by policy
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
    def test_TGACLsDelUsed(self):
        tg = self.tg
        els = tg.be.el['gms_template_acls']
        self.tgels = tgels = tg.be.el['gms_templates']
        tg.tb(index=els['table hdr_prio'])
        temp = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group '%s'" % temp)
        tg.addTempGroup(temp)
        
        for policy in [tgels['link tn_route_policies'], tgels['link tn_opt_policies'], tgels['link tn_qos_policies']]:
            self.step.genStep("Switch to '%s' template" % tgels["link tn_acls"])
            tg.switchTemplate(tgels["link tn_acls"])
            
            self.step.genStep('Add an ACL and click Save')
            name = genRandomChar('alphabet', 8)
            tg.be.button(ui_name=els['button add_acl']).click(2)
            tg.be.inputbox(ui_name=els['inputbox acl_name'], ignore_hidden=True).set(name)
            tg.be.button(ui_name=els['button add']).click(2)
            tg.be.button(ui_name=tgels['button save']).click(3)
            
            self.step.genStep('Switch to "%s" template and add a rule which select the ACL just created, then click Save' % policy)
            tg.switchTemplate(policy)
            orig_entries = tg.tb.data()
            tg.be.button(ui_name=els['button add_rule']).click()
            tg.tb.set(value={els['table hdr_match_criteria']:'ACL %s' % name})
            aftr_entries = tg.tb.data()
            tg.be.button(ui_name=tgels['button save']).click(3)
            tg.waitWaitingDialogInvisiable()
            
            self.step.genStep('Switch back to ACLs template, select the ACL just created and click "Delete ACL" button')
            tg.switchTemplate(tgels["link tn_acls"])
            tg.be.select(section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).set(name)
            tg.be.button(ui_name=els['button del_acl']).click(2)
            self.step.genStep("A prompt dialog with '%s' is displayed for user's confirmation." % els['text del_in_use'])
            assert_true(tg.be.text(ui_name=els['text del_in_use'], section=els['section in_use']).is_displayed())
            self.step.genStep('Click Cancel to ignore this operation')
            tg.be.button(ui_name=els['button cancel'], section=els['section in_use']).click(2)
            self.step.genStep('Verify no changes are made in both templates "%s" and "%s"' % (tgels["link tn_acls"], policy))
            assert_true(name in tg.be.select(section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).options)
            tg.switchTemplate(policy)
            cur_entries = tg.tb.data()
            self.step.genInfo("Expected entries: %s, actual entries:%s" % (aftr_entries, cur_entries))
            assert_true(assertRecordsEqual(aftr_entries, cur_entries))
            
            self.step.genStep('Switch back to ACLs template, select the ACL just created and click "Delete ACL" button')
            tg.switchTemplate(tgels["link tn_acls"])
            tg.be.select(section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).set(name)
            tg.be.button(ui_name=els['button del_acl']).click(2)
            self.step.genStep("A prompt dialog with '%s' is displayed for user's confirmation." % els['text del_in_use'])
            assert_true(tg.be.text(ui_name=els['text del_in_use'], section=els['section in_use']).is_displayed())
            self.step.genStep('Click "%s" to delete all related entries' % els['button del_in_all_temps'])
            tg.be.button(ui_name=els['button del_in_all_temps'], section=els['section in_use']).click(2)
            self.step.genStep("A prompt dialog with '%s' is displayed." % els['text del_succ'])
            assert_true(tg.be.text(ui_name=els['text del_succ'], section=els['section alert']).is_displayed())
            tg.be.button(ui_name=els['button close'], section=els['section alert']).click()
            self.step.genStep('The unsaved change icons are displayed for both templates "%s" and "%s"' % (tgels["link tn_acls"], policy))
            self.step.genStep('Click "Save". The ACL is deleted successfully and the name is not in the list any more')
            tg.be.button(ui_name=tgels['button save']).click(3)
            assert_true(name not in tg.be.select(section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).options)
            tg.switchTemplate(policy)
            cur_entries = tg.tb.data()
            self.step.genInfo("Expected entries: %s, actual entries:%s" % (orig_entries, cur_entries))
            assert_true(assertRecordsEqual(orig_entries, cur_entries))
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
