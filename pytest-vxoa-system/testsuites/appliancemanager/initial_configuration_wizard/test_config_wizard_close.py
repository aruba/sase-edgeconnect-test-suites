import pytest
from api.common.apmgm_dependency import *
from selenium.webdriver.common.by import By

pytestmark = [
    pytest.mark.awacommon,
    pytest.mark.test_config_wizard_close
]
class TestConfigWizardClose(unittest.TestCase):
    """
    VXOA-50790:Verify icon close works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_config_wizard_close(self):
        self.step.genStep('Get original value of configuration wizard.')
        icw = InitConfWizard()
        dlg_elmt = icw.be.icon(attr=icw.el['icon sec_wizard_dlg'])
        self.el_section = dlg_elmt.xpath
        ipb_host_name = icw.be.inputbox(ui_name=icw.el['inputbox def_app_name'], section=self.el_section)
        org_host_name = ipb_host_name.value
        ipb_account = icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section)
        ipb_key = icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section, num=2)
        ipb_tag = icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section, num=3)
        org_account = ipb_account.value
        org_key = ipb_key.value
        org_tag = ipb_tag.value

        self.step.genStep('Change every thing of configuration wizard.')
        ipb_host_name.set('VXOA-50790-name')
        ipb_account.set('VXOA-50790-account')
        ipb_key.set('VXOA-50790-keyVXOA-50790-keyVXOA-50790-keyVXOA-50790-key')
        ipb_tag.set('VXOA-50790-tag')

        self.step.genStep('Click close icon and verify test dialog is closed.')
        icw.be.button(ui_name=icw.el['button def_close'], section=self.el_section).click(1)
        assert_true(icw.be.ec.invisibility_of_element(dlg_elmt.loc))

        self.step.genStep('Reopen test dialog and verify every thing is restored.')
        icw.menu.select()
        icw.be.wait(15).until(icw.be.ec.presence_of_element_located((By.ID, icw.el['id host_name'])))
        time.sleep(6)
        assert_equal(org_host_name, icw.be.inputbox(ui_name=icw.el['inputbox def_app_name'], section=self.el_section).value)
        assert_equal(org_account, icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], section=self.el_section).value)
        assert_equal(org_key, icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], num=2, section=self.el_section).value)
        assert_equal(org_tag, icw.be.inputbox(ui_name=icw.el['inputbox def_account_name'], num=3, section=self.el_section).value)
        icw.be.button(ui_name=icw.el['button def_close'], section=self.el_section).click(1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()