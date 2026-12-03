import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.erasemem,
    pytest.mark.TestEraseMemErase
]
class TestEraseMemErase(unittest.TestCase):
    """
    Verify the function ' Erase Network Memory' works well
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_EraseMemErase(self):
        self.page = EraseNetworkMem()
        self.step.genStep("Verify that the confirm message box is prompted up after click on '%s'" % self.page.el['button def_erase_network_mem'])
        self.page.be.button(ui_name=self.page.el['button def_erase_network_mem']).click(3)
        assert_true(self.page.be.text(ui_name=self.page.el['text confirm'], section=self.page.be.icon(attr=self.page.el['section confirm_msg_box']).xpath).is_displayed())
        assert_true(self.page.be.text(ui_name=self.page.el['text msg_warning'], section=self.page.be.icon(attr=self.page.el['section confirm_msg_box']).xpath).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button erase'], section=self.page.be.icon(attr=self.page.el['section confirm_msg_box']).xpath).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button cancel'], section=self.page.be.icon(attr=self.page.el['section confirm_msg_box']).xpath).is_displayed())
        
        self.step.genStep("Verify that the confirm message box is disappeared after click on '%s'" % self.page.el['button erase'])
        self.page.be.button(ui_name=self.page.el['button erase'], section=self.page.be.icon(attr=self.page.el['section confirm_msg_box']).xpath).click(0.1)
        assert_true(self.page.be.text(ui_name=self.page.el['text msg_erase']).is_displayed())
        
        self.step.genStep("Verify the behavior when clicking on '%s' in the prompted-up message box" % self.page.el['button cancel'])
        self.page.be.button(ui_name=self.page.el['button def_erase_network_mem']).click(5)
        self.page.be.button(ui_name=self.page.el['button cancel'], section=self.page.be.icon(attr=self.page.el['section confirm_msg_box']).xpath).click(0.1)
        assert_false(self.page.be.text(ui_name=self.page.el['text msg_erase']).is_displayed())

               
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
