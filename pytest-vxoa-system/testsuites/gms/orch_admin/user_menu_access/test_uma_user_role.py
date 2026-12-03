import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.user_menu_access,
    pytest.mark.test_UmaUserRole,
    pytest.mark.userrole
]

class TestUmaUserRole(unittest.TestCase):
    """
    Verify user role works properly -- User Menu Access.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.uma = Uma()
        self.init_el = self.uma.be.el['initialization']
        self.common_el = self.uma.be.el['common_element']
        self.login = Login()
    
    def __verify(self, user):
        assert_true(self.login.login(user,user))
        time.sleep(10)
        self.menu.open(self.uma.menu_nav[0],self.uma.menu_nav[1])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep('Verify dialog of user menu access is popped out.')
            uma_dlg = self.uma.be.icon(attr=self.uma.el['icon main_dialog'], attr_partial=False)
            assert_true(uma_dlg.is_displayed())
            
            self.step.genStep('Verify management user can add an menu access.')
            self.dlg_sec = dlg_sec = uma_dlg.xpath
            self.uma.be.button(ui_name=self.uma.el['button def_add'], section=dlg_sec).click()
            bdc_sec = self.uma.be.icon(attr=self.uma.el['icon body_dlg_cal'], attr_partial=False).xpath
            name1 = genRandomChar('alphabet',6)
            self.uma.be.inputbox(ui_name=self.uma.el['inputbox name'], section=bdc_sec).set(name1)
            self.uma.be.button(ui_name=self.uma.el['button cal_ok'], section=bdc_sec).click(0.6)
            assert_true(self.uma.be.text(ui_name=self.uma.el['text save_list_ok']).is_displayed())
            self.uma.be.icon(attr=self.uma.be.el['common_element']['icon msg_close']).click(2)
            
            self.step.genStep('Verify management user can add user into table.')
            self.uma.be.button(ui_name=self.uma.el['button def_add_user'], section=dlg_sec).click(0.5)
            self.uma.tb.set(value={self.uma.el['table mtn']:genRandomChar('alphabet',6)})
            
            self.step.genStep('Verify management user can set default monitor user.')
            self.uma.be.select(ui_name=self.uma.el['select def_dmum'], section=dlg_sec).set(name1)
            
            self.step.genStep('Verify all the setting to the main dialog can be saved successfully.')
            self.uma.be.button(ui_name=self.uma.el['button def_save'], section=dlg_sec).click(1)
            assert_true(self.uma.be.text(ui_name=self.uma.el['text uma_save_ok']).is_displayed())
            
        else:
            self.step.genStep("Verify that monitor user can not open this setting page.")
            assert_true(self.uma.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.uma.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
    
    def test_UmaUserRole(self):
        self.step.genStep("Login GMS via monitor user.")
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via management user.")
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            self.step.genStep('Restore everything and close the dialog.')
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
