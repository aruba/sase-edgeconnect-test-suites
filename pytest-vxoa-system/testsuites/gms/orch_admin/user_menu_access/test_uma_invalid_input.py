import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.user_menu_access,
    pytest.mark.test_UmaInvalidInput
]

class TestUmaInvalidInput(unittest.TestCase):
    """
    Invalid input test for Menu access list.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_UmaInvalidInput(self):
        self.step.genStep("Open dialog of user menu access.")
        self.uma = uma = Uma()
        self.menu = menu = Menu()
        menu.open(uma.menu_nav[0],uma.menu_nav[1])
        
        self.step.genStep('Click "Add" button for adding a new menu access.')
        self.dlg_sec = dlg_sec = uma.be.icon(attr=uma.el['icon main_dialog'], attr_partial=False).xpath
        btn_add = uma.be.button(ui_name=uma.el['button def_add'], section=dlg_sec)
        btn_add.click(1)
        
        bdc_sec = uma.be.icon(attr=uma.el['icon body_dlg_cal'], attr_partial=False).xpath
        ipb_name = uma.be.inputbox(ui_name=uma.el['inputbox name'], section=bdc_sec)
        btn_ok = uma.be.button(ui_name=uma.el['button cal_ok'], section=bdc_sec)
        invalid_td = [[genRandomChar('spec_char',6), uma.el['text err_msg_list_name2']], ['', uma.el['text err_msg_list_name1']]]
        for td in invalid_td:
            self.step.genStep('Input invalid name "%s".' % td[0])
            ipb_name.set(td[0])
            self.step.genStep('Verify error message "%s" is displayed.' % td[1])
            btn_ok.click(0.6)
            assert_true(uma.be.text(ui_name=td[1], section=bdc_sec).is_displayed())
            
        name1 = genRandomChar('alphabet',6)
        self.step.genStep('Input correct name "%s".' % name1)
        ipb_name.set(name1)
        self.step.genStep('Click OK and verify success message for saving this list is poped out.')
        btn_ok.click(0.6)
        assert_true(uma.be.text(ui_name=uma.el['text save_list_ok']).is_displayed())
        uma.be.icon(attr=uma.be.el['common_element']['icon msg_close']).click(2)
            
        self.step.genStep('Add a new record for user menu access.')
        uma.be.button(ui_name=uma.el['button def_add_user'], section=dlg_sec).click(0.5)
        uma.tb.set(value={uma.el['table un']:genRandomChar('alphabet',1)})
        time.sleep(1)
        invalid_td = [['\ue003', uma.el['text err_msg_user_name2']], [genRandomChar('spec_char',3), uma.el['text err_msg_user_name1']], [genRandomChar('alphabet',41), uma.el['text err_msg_user_name3']]]
        for td in invalid_td:
            self.step.genStep('Input invalid name "%s".' % td[0])
            uma.tb.set(value={uma.el['table un']:td[0]})
            self.step.genStep('Verify error message "%s" is displayed.' % td[1])
            assert_true(uma.be.text(ui_name=td[1]).is_displayed())
            uma.be.icon(attr=uma.be.el['common_element']['icon msg_close']).click(1)
            
        name1 = genRandomChar('alphabet',40)
        self.step.genStep('Input correct name "%s".' % name1)
        uma.tb.set(value={uma.el['table un']:name1})
        time.sleep(1)
        self.step.genStep('Click save and verify success message for saving this record is poped out.')
        uma.be.button(ui_name=uma.el['button def_save'], section=dlg_sec).click(1)
        assert_true(uma.be.text(ui_name=uma.el['text uma_save_ok']).is_displayed())

    def tearDown(self):
        try:
            self.step.genStep('Restore every setting.')
            btn_del = self.uma.be.button(ui_name=self.uma.el['button def_del'], section=self.dlg_sec)
            while btn_del.is_enabled():
                btn_del.click(1.5)
                self.uma.be.button(ui_name=self.uma.el['button def_del'], section=self.uma.el['text dmc_title']).click(0.6)
            self.uma.be.button(ui_name=self.uma.el['button def_close'], section=self.dlg_sec).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
