import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awacommon,
    pytest.mark.test_config_wizard_auto_restore_account
]
class TestConfigWizardAutoRestoreAccount(unittest.TestCase):
    """
    VXOA-50801:Verify wrong account name and key can be reset by GMS(During this test, lock for the password is opened).
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_config_wizard_auto_restore_account(self):
        icw = InitConfWizard()
        dlg_elmt = icw.be.icon(attr=icw.el['icon sec_wizard_dlg'])
        self.el_section = dlg_elmt.xpath
        self.org_value = applianceGetByIndex(RestURL.SPPORTAL_REGISTER, icw.test_app)

        self.step.genStep('Unlock key for account key.')
        icw.be.icon(attr=icw.el['icon lock_key'], section=self.el_section).click()

        self.step.genStep('Verify key is showed correctly.')
        ipb_key = icw.be.inputbox(ui_name=icw.el['inputbox def_account_key'], section=self.el_section, num=2)
        assert_equal(ipb_key.value, self.org_value['accountKey'])

        self.step.genStep('Change key to other sting.')
        new_name = 'VXOA-50801'
        new_key = 'VXOA-50801VXOA-50801VXOA-50801VXOA-50801VXOA-50801'
        ipb_key.set(new_key)

        self.step.genStep('Verify key is changed in web page.')
        assert_equal(ipb_key.value, new_key)

        self.step.genStep('Change account name and tag to others and save.')
        icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section).set(new_name)
        icw.be.button(ui_name=icw.el['button def_save'], section=self.el_section).click()

        self.step.genStep('Wait 60 seconds and verify these values are restored by GMS.')
        icw.be.wait(30).until(icw.be.ec.invisibility_of_element(dlg_elmt.loc))
        time.sleep(60)
        new_value = applianceGetByIndex(RestURL.SPPORTAL_REGISTER, icw.test_app)
        assert_equal(new_value, self.org_value)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            appliancePost(RestURL.SPPORTAL_REGISTER, self.org_value)
            Sel().quit()