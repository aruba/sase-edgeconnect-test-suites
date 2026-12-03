import pytest
from api.common.gms_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.gettingstartedwizard,
    pytest.mark.test_getting_started_wizard_default_view,
    pytest.mark.sanity_test
]
class TestGettingStartedWizardDefaultView(unittest.TestCase):
    """
    Verify all options displayed in the 'Getting Started Wizard'
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_getting_started_wizard'])
        
    def test_gettingStartedWizardDefaultView(self):
        gsw = GettingStartedWizard()
        gsw_els = gsw.be.el['gms_getting_started_wizard']
        gsw_actionbar_section = gsw.be.icon(attr=gsw_els['icon actionbar']).xpath
        self.name = self.drive_data["email"][0]

        for i in range(5):
            i += 1
            gsw_content_section = gsw.be.icon(attr=gsw_els['icon wizcontentcontainer'], ignore_hidden=True).xpath
            self.step.genStep("Verify the buttons status")
            prev = gsw.be.link(ui_name = gsw_els['link previous'], section = gsw_actionbar_section)
            next = gsw.be.link(ui_name = gsw_els['link next'], section = gsw_actionbar_section)
            apply = gsw.be.link(ui_name = gsw_els['link apply'], section = gsw_actionbar_section)
            assert_true('Disabled' in prev.attr_class) if i == 1 else assert_false('Disabled' in prev.attr_class)
            assert_true('Disabled' in next.attr_class) if i == 5 else assert_false('Disabled' in next.attr_class)
            assert_false('Disabled' in apply.attr_class) if i == 5 else assert_true('Disabled' in apply.attr_class)

            self.step.genStep("Verify the web elements are displayed in step %s." % i)
            elements = gsw.be.el['gms_getting_started_wizard_step%s' % i]
            if i == 4:
                if gsw.be.inputbox(ui_name=gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_alarms_to'],section=gsw_content_section).is_displayed():
                    gsw.be.inputbox(ui_name=gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_alarms_to'],section=gsw_content_section).set(self.name)
            for key, val in list(elements.items()):
                self.step.genInfo("Verify the element '%s' is displayed." % val)
                if i < 4:
                    assert_true(gsw.be.auto_detect(element_type=key, ui_name=val, section=gsw_content_section, ignore_hidden=True).is_displayed())
                elif i == 4:
                    if key in ['inputbox send_test_email_to','button test']:
                        assert_true(gsw.be.auto_detect(element_type=key, ui_name=val, section=gsw_content_section).is_displayed())
                    elif key in ['inputbox email_reports_to','inputbox email_alarms_to']:
                         pass
                    else:
                        assert_true(gsw.be.auto_detect(element_type=key, ui_name=val, axes='following', section=gsw_content_section).is_displayed())
                else:
                    if "app_" in key or "gms_" in key:
                        assert_true(gsw.be.auto_detect(element_type=key, ui_name=val, section=gsw_content_section).is_displayed())
            if i < 5:
                next.click(2)
            else:
                gsw.be.icon(attr=gsw.be.el['common_element']['icon delete_icon'],section=gsw.be.el['gms_getting_started_wizard']['title getting_started_wizard'],ignore_hidden=True).click()

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
