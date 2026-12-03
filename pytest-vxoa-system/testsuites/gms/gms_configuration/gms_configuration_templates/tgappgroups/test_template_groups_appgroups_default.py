import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgappgroups,
    pytest.mark.test_template_groups_appgroups_default,
    pytest.mark.sanity_test
]
class TestTemplateGroupsAppgroupsDefault(unittest.TestCase):
    """
    Verify app groups settings in default template group
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_templateGroupsAppgroupsDefault(self):
        tg =self.tg
        els = tg.be.el['gms_templates']
        ag_els = tg.be.el['gms_templates_appgroups']

        self.step.genStep("Switch to %s, and check the status." % els['default_temp_group'])
        self.tg.deselectAllTemplates()
        tg.switchTemplate(els['link tn_app_groups'])
        tg.be.button(ui_name = els['button save']).click()
        tg.waitWaitingDialogInvisiable()

        self.step.genStep("Verify the buttons' status")
        assert_false(tg.be.button(ui_name = els['button save']).is_enabled())
        assert_false(tg.be.button(ui_name = els['button cancel']).is_enabled())
        assert_true(tg.be.button(ui_name = els['button saveas']).is_enabled())
        assert_true(tg.be.button(ui_name = els['button apply_templates']).is_enabled())

        self.step.genStep("Verify the status of Merge is enabled")
        assert_true(tg.be.radiobutton(ui_name = ag_els['radiobutton merge'], ignore_hidden=True).value)

        self.step.genStep("Verify default application groups")
        curr_groups = tg.tb.data()
        default_group = list(self.drive_data['default_app_group'])
        default_group.append('')
        self.step.genInfo("Default application group is %s" % default_group)

        assert_true(assertRecordsEqual(curr_groups,[default_group]))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
