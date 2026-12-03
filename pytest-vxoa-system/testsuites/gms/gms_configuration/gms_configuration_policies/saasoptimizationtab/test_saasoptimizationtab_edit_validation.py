import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_edit_validation
]
class TestSaasoptimizationTabEditValidation(unittest.TestCase):
    """
    Function validation after click edit
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.tree.select(self.appliance_1)
        self.menu = Menu()
        self.report = SaasoptimizationTab()
        self.common_el = self.report.be.el['common_element']
        self.report.vel=self.report.be.el['vxoa_conf_saasopt']
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def __verifyStatus(self, btn):
        assert_equal(not btn, self.report.be.button(ui_name = self.report.vel['button def_apply'],section=self.edit_section).is_enabled())
        assert_equal(btn, self.report.be.button(ui_name = self.report.vel['button def_cancel'],section=self.edit_section).is_enabled())
        
    def test_SaasoptimizationTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=20)
        self.step.genStep("verify the status about apply and cancel")
        assert_equal(False, self.report.be.button(ui_name = self.report.vel['button def_apply'],section=self.edit_section).is_enabled())
        assert_equal(False, self.report.be.button(ui_name = self.report.vel['button def_cancel'],section=self.edit_section).is_enabled())
        
        self.step.genStep('Verify valid range of %s' % self.report.vel['inputbox def_rtt_calc_int'])
        rtt_calc_int_range = self.report.getRttCalcIntRange()
        self.report.be.inputbox(ui_name = self.report.vel['inputbox def_rtt_calc_int'],section=self.edit_section).set(rtt_calc_int_range[0]-1)
        self.step.genInfo('Verify the error msg %s' % self.report.vel['text rtt_err_msg_less'])
        assert_true(self.report.be.text(ui_name = self.report.vel['text rtt_err_msg_less'],section=self.edit_section).is_displayed())
        self.__verifyStatus(True)
        self.step.genInfo('Verify the error msg %s' % self.report.vel['text rtt_err_msg_greater'])
        self.report.be.inputbox(ui_name = self.report.vel['inputbox def_rtt_calc_int'],section=self.edit_section).set(rtt_calc_int_range[1] + 1)
        assert_true(self.report.be.text(ui_name = self.report.vel['text rtt_err_msg_greater'],section=self.edit_section).is_displayed())
        self.__verifyStatus(True)
        self.step.genStep("verify the invalid character input to it")
        self.report.be.inputbox(ui_name = self.report.vel['inputbox def_rtt_calc_int'],section=self.edit_section).set(genRandomChar('alphabet', 6))
        assert_true(self.report.be.text(ui_name = self.report.vel['text rtt_err_msg_less'],section=self.edit_section).is_displayed())
        self.__verifyStatus(True)
        self.step.genStep("verify the apply error message")
        self.report.be.inputbox(ui_name = self.report.vel['inputbox def_rtt_calc_int'],section=self.edit_section).set("")
        self.report.be.button(ui_name = self.report.vel['button def_apply'],section=self.edit_section).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text fail_to_apply']).is_displayed())
        self.report.be.button(ui_name = self.report.vel['button def_cancel'],section=self.edit_section).click()
        self.report.waitWaitingDialogInvisiable()

    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        

