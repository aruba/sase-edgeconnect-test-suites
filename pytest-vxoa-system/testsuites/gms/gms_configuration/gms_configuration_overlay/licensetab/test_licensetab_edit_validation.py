import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.licensetab,
    pytest.mark.test_licensetab_edit_validation
]
class TestLicenseTabEditValidation(unittest.TestCase):
    """
    Validations for Licenses tab Edit dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.app = ApMgmGlobals.getAppliance()
        self.app_name = self.app['mgmt_addr'] + ' ' + '(' + self.app['name'].upper() + ')'
        self.tree.select(self.app_name)
        self.menu = Menu()
        self.report = Licensestab()
        self.report.vel = self.report.be.el['vxoa_admin_license']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_LicenseTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        
        self.msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        
        self.report.be.inputbox(ui_name=self.report.vel['inputbox license_key'], section=self.edit_section).set(genRandomChar(length=40))
        time.sleep(2)
        assert_true(self.msg_bar.is_displayed())
        assert_equal(self.msg_bar.text, self.report.vel['text invalid_key'])
        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
