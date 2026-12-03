import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.pppoetab,
    pytest.mark.test_pppoetab_edit_validation
]
class TestpppoeTabEditValidation(unittest.TestCase):
    """
    Validations for PPPoE tab Edit dialog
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
        self.report = Pppoetab()
        self.report.vel = self.report.be.el['vxoa_conf_pppoe']
        self.common_el = self.report.be.el['common_element']
        
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'router'))
        spsession.close()
        time.sleep(20)
        
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_pppoeTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        
        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        sec = "%s - %s" % (self.report.vel['text a_p_add_pppoe'], self.app['name'].upper())

        self.step.genStep("Click the 'Add' button")
        self.report.be.button(ui_name=self.report.vel['button def_add']).click(2)
        self.report.be.button(ui_name=self.report.vel['button a_p_add'], section=sec).click(2)
        self.step.genStep("Verify the message:%s" %self.report.vel['text invalid_user_name'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text invalid_user_name'])

        self.step.genStep("Verify the message:%s" %self.report.vel['text invalid_password'])
        username = genRandomChar(str_type = "alphabet",length=5)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox a_p_user_name'], section=sec,axes="following-sibling").set(username)
        self.report.be.button(ui_name=self.report.vel['button a_p_add'], section=sec).click(2)
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text invalid_password'])

        self.step.genStep("Verify the message:%s" %self.report.vel['text two_pppo'])
        self.report.be.inputbox(ui_name=self.report.vel['inputbox a_p_user_name'], section=sec,axes="following-sibling").set(genRandomChar(str_type = "alphabet",length=5))
        self.report.be.inputbox(ui_name=self.report.vel['inputbox a_p_password'], section=sec,axes="following-sibling").set(genRandomChar(str_type = "alphabet",length=5))
        self.report.be.button(ui_name=self.report.vel['button a_p_add'], section=sec).click(2)
        self.report.be.button(ui_name=self.report.vel['button def_add']).click(2)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox a_p_user_name'], section=sec,axes="following-sibling").set(genRandomChar(str_type = "alphabet",length=5))
        self.report.be.inputbox(ui_name=self.report.vel['inputbox a_p_password'], section=sec,axes="following-sibling").set(genRandomChar(str_type = "alphabet",length=5))
        self.report.be.button(ui_name=self.report.vel['button a_p_add'], section=sec).click(2)
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text two_pppo'])
        self.report.be.button(ui_name=self.report.vel['button def_cancel'], section=sec).click(2)
        
    def tearDown(self):
        try:
            spsession = ApplianceSession(self.app)
            assert_true(setSystemMode(spsession, 'bridge'))
            spsession.close()
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
