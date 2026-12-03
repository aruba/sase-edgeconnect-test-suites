import pytest
from api.common.gms_dependency import *
import time
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgappgroups,
    pytest.mark.test_template_groups_appgroups_add_del_update
]
class TestTemplateGroupsAppgroupsAddDelUpdate(unittest.TestCase):
    """
    Verify user can add/update/delete groups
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
        
    def test_templateGroupsAppgroupsAddDelUpdate(self):
        tg = self.tg
        new_tg_name = self.new_tg_name
        els = self.els
        ag_els = self.ag_els

        
        self.step.genStep("Create a new template group %s" % new_tg_name)
        tg.addTempGroup(new_tg_name)

        self.step.genStep("Switch to %s template." % els['link tn_app_groups'])
        tg.switchTemplate(els['link tn_app_groups'])

        orig_groups = tg.tb.data()

        self.step.genStep("Add a application group")
        tg.be.button(ui_name = ag_els['button add_group']).click(2)
        tg.be.button(ui_name = els['button save']).click(5)

        curr_groups = tg.tb.data()
        default_added_app_grp = self.drive_data['default_added_app_group']
        added_grp = list(default_added_app_grp)
        added_grp.append('')
        added_records = []
        added_records.append(added_grp)
        assert_true( assertInserted(orig_groups, curr_groups, added_records))

        self.step.genStep("Change the group name")
        group_name = genRandomChar("alphabet", 8)
        tg.tb.set(row = len(curr_groups), value = {ag_els['table hdr_grpname']:group_name})
        tg.be.button(ui_name = els['button save']).click(5)
        curr_groups = tg.tb.data()
        assert_true( group_name in curr_groups[-1] )

        self.step.genStep("Change the applications in the group")
        tg.tb.select(row=len(curr_groups),column = ag_els['table hdr_apps'])
        tg.be.button(ui_name = ag_els['button select_opts']).click()
        allapps = tg.getAllAppsList()
        k = random.randint(1, len(allapps))
        sel_apps = random.sample(allapps,k)
        sel_apps.sort()
        tg.be.text(ui_name = ag_els['text unselect_all_app']).click()
        for app in sel_apps:
            tg.be.checkbox(ui_name = app, section = ag_els['section builtin_apps']).set(True)
        tg.be.button(ui_name = els['button save']).click(5)
        curr_groups = tg.tb.data()
        curr_apps = curr_groups[-1][1].split(',')
        curr_apps.sort()
        
        self.step.genStep("Verify the randomly selected apps are in the group")
        assert_equal(sel_apps, curr_apps)

        self.step.genStep("Delete the application group")
        tg.tb.delete(row = len(curr_groups))
        tg.be.button(ui_name = els['button save']).click(5)
        curr_groups = tg.tb.data()
        
        self.step.genStep("Verify the group is deleted")
        assert_equal(orig_groups, curr_groups)

    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
