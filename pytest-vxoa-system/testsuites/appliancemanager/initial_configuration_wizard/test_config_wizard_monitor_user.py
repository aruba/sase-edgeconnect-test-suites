import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awacommon,
    pytest.mark.test_config_wizard_monitor_user
]
class TestConfigWizardMonitorUser(unittest.TestCase):
    """
    VXOA-50791:Verify monitor user works well to access page "Initial Config Wizard".
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data['monitor_user'][0], self.drive_data['monitor_user'][1]))
    
    def test_config_wizard_monitor_user(self):
        self.step.genStep('Get original configuration of test page from rest URL.')
        icw = InitConfWizard()
        dlg_elmt = icw.be.icon(attr=icw.el['icon sec_wizard_dlg'])
        self.el_section = dlg_elmt.xpath
        host_name = applianceGetByIndex(RestURL.HOSTNAME, icw.test_app)['hostname']
        self.org_value = applianceGetByIndex(RestURL.SPPORTAL_REGISTER, icw.test_app)

        self.step.genStep('Change every thing in test page.')
        test_num = 'VXOA-50791'
        icw.be.inputbox(ui_name=icw.el['inputbox def_app_name'], section=self.el_section).set(test_num)
        icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section).set(test_num+'account')
        icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section, num=2).set(test_num+test_num+test_num)
        icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section, num=3).set(test_num+'tag')

        self.step.genStep('Click button save and verify error message of having no sufficient privileges is popped out.')
        icw.be.button(ui_name=icw.el['button def_save'], section=self.el_section).click(1)
        assert_true(icw.be.text(ui_name=icw.be.el['common_element']['text no_permission']).is_displayed())

        self.step.genStep('Verify nothing is changed through checking rest URL.')
        assert_equal(host_name, applianceGetByIndex(RestURL.HOSTNAME, icw.test_app)['hostname'])
        cur_value = applianceGetByIndex(RestURL.SPPORTAL_REGISTER, icw.test_app)
        assert_equal(self.org_value, cur_value)
        icw.be.button(ui_name=icw.el['button def_close'], section=self.el_section).click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            appliancePost(RestURL.SPPORTAL_REGISTER, self.org_value)
            Sel().quit()