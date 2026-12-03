import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.silverpcportal,
    pytest.mark.test_silverpcportal_validation_test
]
class TestsilverpcportalValidationtest(unittest.TestCase):
    """
    Verify Ecorg cloud portal ---validation test
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.sp = SilverpcPortal()
        self.menu.open(self.sp.menu_nav[0],self.sp.menu_nav[1])
        
    def test_silverpcportalValidationtest(self):
        hostname = self.drive_data['hostname'][0]
        portip = self.drive_data['portnum'][0]
        
        self.step.genStep("verify that the host field should not contain special characters")
        self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_host'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).set(genRandomChar('spec_char',10))
        assert_true(self.sp.be.text(ui_name=self.sp.el['text invalid_msg']).is_displayed())
        
        self.step.genStep("verify that '%s' field should not be empty" % self.sp.el['inputbox def_port'])
        self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_host'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).set(genRandomChar('alphabet',6))
        self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_port'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).set('')
        assert_true(self.sp.be.text(ui_name=self.sp.el['text port_empty_msg']).is_displayed())
        
        self.step.genStep("verify that the port field should not contain special characters")
        self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_port'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).set(genRandomChar('spec_char',10))
        assert_true(self.sp.be.text(ui_name=self.sp.el['text port_invalid_msg']).is_displayed())
        
        self.step.genStep("verify the unreanable when entering wrong hostname")
        self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_host'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).set(genRandomChar('alphabet',6))
        self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_port'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).set(portip)
        self.sp.be.button(ui_name=self.sp.el['button def_save'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).click(1)
        assert_equal(self.sp.be.icon(attr=self.sp.el['icon portalstatus'],ignore_hidden = True).text,self.sp.el['text host_unreach'])
    
        self.step.genStep("verify that it can get the right msg when reach the address")
        self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_host'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).set(hostname)
        self.sp.be.inputbox(ui_name=self.sp.el['inputbox def_port'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).set(portip)
        msg_bar_xpath = self.sp.be.icon(attr=self.sp.be.el['common_element']['icon global_msg']).xpath
        self.sp.be.button(ui_name=self.sp.el['button def_save'],section=self.sp.be.icon(attr=self.sp.el['icon page_section'])).click(1)
        self.sp.be.wait(10).until(self.sp.be.ec.text_to_be_present_in_element(msg_bar_xpath, self.sp.el['text save_msg']))

    def tearDown(self):
        try:
            self.sp.be.button(ui_name=self.sp.el['button def_close']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
