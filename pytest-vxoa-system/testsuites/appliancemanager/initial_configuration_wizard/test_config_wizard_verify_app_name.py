import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awacommon,
    pytest.mark.test_config_wizard_verify_app_name
]
class TestConfigWizardVerifyHostName(unittest.TestCase):
    """
    VXOA-50725:Verify host name can be showed correctly and can be changed.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_config_wizard_verify_app_name(self):
        icw = InitConfWizard()
        dlg_elmt = icw.be.icon(attr=icw.el['icon sec_wizard_dlg'])
        self.el_section = dlg_elmt.xpath

        self.step.genStep("Verify host name are showed correctly.")
        ipb_app_name = icw.be.inputbox(ui_name=icw.el['inputbox def_app_name'], section=self.el_section)
        host_name = applianceGetByIndex(RestURL.HOSTNAME, icw.test_app)['hostname']
        assert_equal(ipb_app_name.value, host_name)

        self.step.genStep("Change host name and save.")
        new_name = host_name + 'VXOA-50725'
        ipb_app_name.set(new_name)
        icw.be.button(ui_name=icw.el['button def_save'], section=self.el_section).click(5)

        self.step.genStep('Verify this name is changed successfully through checking rest URL.')
        real_new_name = applianceGetByIndex(RestURL.HOSTNAME, icw.test_app)['hostname']
        assert_equal(new_name, real_new_name)
        icw.be.wait(30).until(icw.be.ec.invisibility_of_element(dlg_elmt.loc))

        self.step.genStep('Restore this name.')
        icw.menu.select()
        icw.be.inputbox(ui_name=icw.el['inputbox def_app_name'], section=self.el_section).set(host_name)
        icw.be.button(ui_name=icw.el['button def_save'], section=self.el_section).click(10)
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()