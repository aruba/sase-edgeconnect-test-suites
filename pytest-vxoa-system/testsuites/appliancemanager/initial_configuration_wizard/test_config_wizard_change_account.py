import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awacommon,
    pytest.mark.test_config_wizard_change_account
]
class TestConfigWizardChangeAccount(unittest.TestCase):
    """
    VXOA-50802:Verify account name, key and appliance tag can be changed and saved.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_config_wizard_change_account(self):
        icw = InitConfWizard()
        dlg_elmt = icw.be.icon(attr=icw.el['icon sec_wizard_dlg'])
        self.el_section = dlg_elmt.xpath
        self.org_value = applianceGetByIndex(RestURL.SPPORTAL_REGISTER, icw.test_app)

        self.step.genStep('Change account name, key and tag to others and save.')
        new_name = 'VXOA-50802'
        new_key = 'VXOA-50802VXOA-50802VXOA-50802VXOA-50802VXOA-50802'
        new_tag = 'VXOA-50802'
        icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section).set(new_name)
        icw.be.inputbox(ui_name=icw.el['inputbox def_account_key'], section=self.el_section, num=2).set(new_key)
        icw.be.inputbox(ui_name=icw.el['inputbox def_app_tag'], section=self.el_section, num=3).set(new_tag)
        icw.be.button(ui_name=icw.el['button def_save'], section=self.el_section).click()

        self.step.genStep('Verify success message for the apply is showed.')
        assert_true(icw.be.text(ui_name=icw.el['text apply_ok']).is_displayed())

        self.step.genStep('Verify these values are changed through checking rest url.')
        icw.be.wait(30).until(icw.be.ec.invisibility_of_element(dlg_elmt.loc))
        time.sleep(6)
        new_value = applianceGetByIndex(RestURL.SPPORTAL_REGISTER, icw.test_app)
        assert_equal(new_value['account'], new_name)
        assert_equal(new_value['accountKey'], new_key)
        assert_equal(new_value['site'], new_tag)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            appliancePost(RestURL.SPPORTAL_REGISTER, self.org_value)
            Sel().quit()