import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awacommon,
    pytest.mark.test_config_wizard_input_invalidation
]
class TestConfigWizardInputInvalidation(unittest.TestCase):
    """
    VXOA-50834:Do all kinds of invalidation test on input boxes in wizard page.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_config_wizard_input_invalidation(self):
        icw = InitConfWizard()
        dlg_elmt = icw.be.icon(attr=icw.el['icon sec_wizard_dlg'])
        self.el_section = dlg_elmt.xpath

        self.step.genStep('Clear appliance host name and verify error message "{}" is popped out.'
                          .format(icw.el['text err_msg_empty_name']))
        ipb_app_name = icw.be.inputbox(ui_name=icw.el['inputbox def_app_name'], section=self.el_section)
        ipb_app_name.set('')
        assert_true(icw.be.text(ui_name=icw.el['text err_msg_empty_name']).is_displayed())

        self.step.genStep('Input special characters to host name and verify error message "{}" is popped out.'
                          .format(icw.el['text err_msg_invalid_name']))
        invalid_name = genRandomChar("spec_char", 8)
        ipb_app_name.set(invalid_name)
        assert_true(icw.be.text(ui_name=icw.el['text err_msg_invalid_name']).is_displayed())

        self.step.genStep('Input 61 characters to host name and verify error message "{}" is popped out.'
                          .format(icw.el['text err_msg_long_name']))
        long_name = genRandomChar("alphabet", 61)
        ipb_app_name.set(long_name)
        assert_true(icw.be.text(ui_name=icw.el['text err_msg_long_name']).is_displayed())

        self.step.genStep('Input correct name and verify error message is closed.')
        correct_name = genRandomChar("alphabet", 6)
        ipb_app_name.set(correct_name)
        assert_false(icw.be.icon(attr=icw.be.el['common_element']['icon global_msg']).is_displayed())
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()