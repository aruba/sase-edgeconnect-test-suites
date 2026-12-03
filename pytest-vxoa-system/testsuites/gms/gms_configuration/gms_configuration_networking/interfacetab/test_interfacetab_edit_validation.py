import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_interfacetab_edit_validation
]
class TestInterfaceTabEditValidation(unittest.TestCase):
    """
    Validations for Interface tab Edit dialog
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
        self.report = InterfaceTab()
        self.report.vel = self.report.be.el['vxoa_conf_interfaces']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_InterfaceTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
        
        self.msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        
        self.step.genStep("Set invalid values to MTU.")
        invalid_vals = {self.report.vel['text invalid_mtu_integer']:[genRandomChar(length=2)],
                        self.report.vel['text invalid_mtu_range']:[699, 9001]}
        for err, vals in list(invalid_vals.items()):
            for val in vals:
                self.report.vtb.set(row=1, value={self.report.vel['table mtu']:val})
                assert_true(self.msg_bar.is_displayed())
                assert_equal(self.msg_bar.text, err)
        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
