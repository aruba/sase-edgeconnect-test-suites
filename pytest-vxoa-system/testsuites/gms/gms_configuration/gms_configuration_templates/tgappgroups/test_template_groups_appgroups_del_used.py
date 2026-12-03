import pytest
from api.common.gms_dependency import *
import time
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgappgroups,
    pytest.mark.test_template_groups_appgroups_del_used
]
class TestTemplateGroupsAppgroupsAddDelUpdate(unittest.TestCase):
    """
    Verify the prompt message when deleting app group used by policy rules.
    And verify cancel and delete functionalities
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        menu = Menu()
        self.tg = TemplateGroups()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.new_tg_name = genRandomChar("alphabet", 8)
        self.els = self.tg.be.el['gms_templates']
        self.ag_els = self.tg.be.el['gms_templates_appgroups']
        
    def test_templateGroupsAppgroupsDelUsed(self):
        tg = self.tg
        new_tg_name = self.new_tg_name
        els = self.els
        ag_els = self.ag_els

        
        self.step.genStep("Create a new template group %s" % new_tg_name)
        tg.addTempGroup(new_tg_name)

        self.step.genStep("Switch to %s template." % els['link tn_app_groups'])
        tg.switchTemplate(els['link tn_app_groups'])
        time.sleep(5)

        orig_groups = tg.tb.data()

        self.step.genStep("Add a application group")
        tg.be.button(ui_name = ag_els['button add_group']).click(2)
        tg.be.button(ui_name = els['button save']).click(5)

        curr_groups = tg.tb.data()

        self.step.genStep("Change the group name")
        group_name = genRandomChar("alphabet", 8)
        tg.tb.set(row=len(curr_groups), value={ag_els['table hdr_grpname']:group_name})
        tg.be.button(ui_name = els['button save']).click(5)
        curr_groups = tg.tb.data()
        assert_true( group_name in curr_groups[-1] )

        self.step.genStep("Change the applications in the group")
        tg.tb.select(row=len(curr_groups),column = ag_els['table hdr_apps'])
        tg.be.button(ui_name = ag_els['button select_opts']).click()
        allapps = tg.getAllAppsList()
        sel_app = random.choice(allapps)
        tg.be.text(ui_name = ag_els['text unselect_all_app']).click()
        tg.be.checkbox(ui_name = sel_app, section = ag_els['section builtin_apps']).set(True)
        tg.be.button(ui_name = els['button save']).click(5)
        curr_groups = tg.tb.data()

        self.step.genStep("Add policy rules to use the application group")
        plist = ['route', 'qos', 'opt']
        for p in plist:
            tg.switchTemplate(els['link tn_' + p + '_policies'])
            time.sleep(2)
            tg.be.button(ui_name = els['button add_rule']).click(1)
            tg.tb.set(value={self.tg.be.el['gms_templates_route_policies']['table match_criteria']:'Application %s' % group_name})
        tg.switchTemplate(els['link tn_app_groups'])
        tg.be.button(ui_name = els['button save']).click(5)

        self.step.genStep("Verify the prompt message when deleting the in use app group")
        tg.tb.delete(row=len(curr_groups))
        assert_true(tg.be.text(ui_name =  ag_els['text app_group_is_in_use_del_msg']).is_displayed())

        self.step.genStep("Click Cancel")
        tg.be.button(ui_name = els['button cancel'], section = ag_els['section app_group_is_in_use']).click(5)


        self.step.genStep("Verify the app group is not deleted")
        curr_groups_cancel = tg.tb.data()
        assert_equal(curr_groups, curr_groups_cancel)

        self.step.genStep("Verify the policy rules using the app group were not delete either")
        for p in plist:
            tg.switchTemplate(els['link tn_' + p + '_policies'])
            assert_true('Application %s' % group_name in tg.tb.data()[0])

        self.step.genStep("Delete the application group")
        tg.switchTemplate(els['link tn_app_groups'])
        time.sleep(5)
        tg.tb.delete(len(curr_groups))
        tg.be.button(ui_name = ag_els['button del_in_all_templates']).click(1)
        assert_true(tg.be.text(ui_name = ag_els['text app_group_dependent_deleted_msg']).is_displayed())
        tg.be.button(ui_name = els['button close']).click(1)
        tg.be.button(ui_name = els['button save']).click(5)
        self.step.genStep("Verify the group is deleted")
        curr_groups = tg.tb.data()
        assert_equal(orig_groups, curr_groups)

        self.step.genStep("Verify the policy rules using the application group were deleted also")
        for p in plist:
            tg.switchTemplate(els['link tn_' + p + '_policies'])
            time.sleep(2)
            assert_equal(tg.tb.data(),[])

    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
