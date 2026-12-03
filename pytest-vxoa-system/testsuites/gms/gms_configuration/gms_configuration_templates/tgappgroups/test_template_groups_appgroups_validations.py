import pytest
from api.common.gms_dependency import *
import time
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgappgroups,
    pytest.mark.test_template_groups_appgroups_validations
]
class TestTemplateGroupsAppgroupsValidations(unittest.TestCase):
    """
    Validations for group name length 0< len <= 64
    Group name cannot be same as application name
    Cannot exceeded 128 applications per application group
    Group name must be unique
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        viewmenu = self.drive_data["viewmenu"][0]
        self.checkbox = self.drive_data["checkbox"][0]
        menu = Menu()
        self.tg = TemplateGroups()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.new_tg_name = genRandomChar("alphabet", 8)
        self.els = self.tg.be.el['gms_templates']
        self.ag_els = self.tg.be.el['gms_templates_appgroups']
        
    def test_templateGroupsAppgroupsValidations(self):
        tg = self.tg
        new_tg_name = self.new_tg_name
        els = self.els
        ag_els = self.ag_els

        self.step.genStep("Create a new template group %s" % new_tg_name)
        tg.addTempGroup(new_tg_name)

        self.step.genInfo("Switch to %s template." % els['link tn_uda'])
        tg.switchTemplate(els['link tn_uda'])
        for i in range(int(self.drive_data['num_groups'][0])):
            tg.be.button(ui_name = els['button add_rule']).click()
        tg.be.button(ui_name = els['button save']).click(5)
        
        self.step.genStep("Switch to %s template." % els['link tn_app_groups'])
        tg.switchTemplate(els['link tn_app_groups'])
        tg.be.button(ui_name = els['button save']).click(5)
        tg.switchTemplate(els['link tn_app_groups'])

        self.step.genStep("Verify %s" % ag_els['text alert_appgroups_name_empty'])
        tg.tb.set(row = 1,value = {ag_els['table hdr_grpname']:'\ue003'})
        assert_true(tg.be.text(ui_name = ag_els['text alert_appgroups_name_empty']).is_displayed())

        
        self.step.genStep("Verify %s" % ag_els['text alert_appgroups_name_toolong'])
        tg.tb.set(row = 1,value = {ag_els['table hdr_grpname']:genRandomChar("alphabet", 65)})
        assert_true(tg.be.text(ui_name = ag_els['text alert_appgroups_name_toolong']).is_displayed())
        tg.tb.set(row = 1,value = {ag_els['table hdr_grpname']:genRandomChar("alphabet", 8)})

        self.step.genStep("Verify %s" % ag_els['text alert_appgroups_name_sameasapp'])
        curr_groups = tg.tb.data()
        new_name = random.choice(curr_groups[0][1].split(','))
        tg.tb.set(row = 1,value = {ag_els['table hdr_grpname']:new_name})
        assert_true(tg.be.text(ui_name = ag_els['text alert_appgroups_name_sameasapp']).is_displayed())
        tg.tb.set(row = 1,value = {ag_els['table hdr_grpname']:genRandomChar("alphabet", 8)})

        self.step.genStep("Verify %s" % ag_els['text alert_appgroups_apps_toomany'])
        tg.tb.select(row = 1,column = ag_els['table hdr_apps'])
        label = "%d selected" % len(curr_groups[0][1].split(','))
        tg.be.button(ui_name = label).click(1)
        tg.be.text(ui_name = ag_els['text select_all_app']).click()
        assert_true(tg.be.text(ui_name = ag_els['text alert_appgroups_apps_toomany']).is_displayed())
        
        self.step.genStep("Verify %s" % ag_els['text alert_appgroups_name_duplicated'])
        tg.be.button(ui_name = els['button cancel']).click(5)
        tg.switchTemplate(els['link tn_app_groups'])
        tg.be.button(ui_name = ag_els['button add_group']).click()
        duplicated_name = genRandomChar("alphabet", 8)
        tg.tb.set(row = 1,value = {ag_els['table hdr_grpname']:duplicated_name})
        tg.tb.set(row = 2,value = {ag_els['table hdr_grpname']:duplicated_name})
        assert_true(tg.be.text(ui_name = ag_els['text alert_appgroups_name_duplicated']).is_displayed())

        self.step.genStep("Verify Group names are not case-sensitive")
        tg.tb.set(row = 1,value = {ag_els['table hdr_grpname']:duplicated_name.lower()})
        tg.tb.set(row = 2,value = {ag_els['table hdr_grpname']:duplicated_name.upper()})
        assert_true(tg.be.text(ui_name = ag_els['text alert_appgroups_name_duplicated']).is_displayed())
        tg.be.button(ui_name = els['button cancel']).click(5)

    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
