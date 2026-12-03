import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.loggingtab,
    pytest.mark.test_loggingtab_edit_validation
]
class TestLoggingTabEditValidation(unittest.TestCase):
    """
    Validations for Logging tab Edit dialog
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
        self.report = LoggingTab()
        self.report.vel = self.report.be.el['vxoa_support_log_set']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_LoggingTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
        
        self.msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        
        threshold_size = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_log_cfg_max_size'], ignore_hidden=True)
        threshold_size_validate = self.report.be.icon(attr=self.report.vel['icon validate'], num=1, section=self.edit_section)
        keep_number = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_log_cfg_keep_num'], ignore_hidden=True)
        keep_number_validate = self.report.be.icon(attr=self.report.vel['icon validate'], num=2, section=self.edit_section)
        add = self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.edit_section)
        
        self.step.genStep("Set invalid values to %s." % self.report.vel['inputbox def_log_cfg_max_size'])
        threshold_size.set(genRandomChar('alphabet', 2))
        self.__verify(threshold_size_validate, self.report.vel['text err_enter_digit'])
        threshold_size.set(0)
        self.__verify(threshold_size_validate, self.report.vel['text err_threshold_size1'])
        threshold_size.set(51)
        self.__verify(threshold_size_validate, self.report.vel['text err_threshold_size2'])
        threshold_size.set(random.randint(1,50))
        
        self.step.genStep("Set invalid values to %s." % self.report.vel['inputbox def_log_cfg_keep_num'])
        keep_number.set(genRandomChar('alphabet', 2))
        self.__verify(keep_number_validate, self.report.vel['text err_enter_digit'])
        keep_number.set(0)
        self.__verify(keep_number_validate, self.report.vel['text err_keep_number1'])
        keep_number.set(101)
        self.__verify(keep_number_validate, self.report.vel['text err_keep_number2'])
        keep_number.set(random.randint(1,100))
        
        self.step.genStep("Set invalid values to %s." % self.report.vel['table hdr_rcv'])
        self.report.vtb.delete()
        add.click()
        self.report.vtb.set(value=['\ue003', None, None])
        self.__verify(self.msg_bar, self.report.vel['text err_empty_receiver'])
        self.report.vtb.set(value=["1.1.1.256", None, None])
        self.__verify(self.msg_bar, self.report.vel['text err_invalid_receiver'])
        self.report.vtb.set(value=[(lab_credentials.get('ip_2727')), None, None])
        self.__verify(self.msg_bar, self.report.vel['text err_loopback_addr'])
        self.report.vtb.set(value=[(lab_credentials.get('ip_3140')), None, None])
        self.__verify(self.msg_bar, self.report.vel['text err_multicast_addr'])
    
    def __verify(self, obj, error):
        self.step.genStep("Verify error '%s' is displayed." % error)
        assert_true(obj.is_displayed())
        assert_equal(obj.text, error)
        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
