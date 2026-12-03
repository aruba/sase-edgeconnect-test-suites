import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.user_menu_access,
    pytest.mark.test_UmaAddEditDelList
]

class TestUmaAddEditDelList(unittest.TestCase):
    """
    Verify Menu access list can be added, edited and deleted.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_UmaAddEditDelList(self):
        self.step.genStep("Open dialog of user menu access.")
        uma = Uma()
        menu = Menu()
        menu.open(uma.menu_nav[0],uma.menu_nav[1])
        
        #Verify the add function.
        self.step.genStep('Click "Add" button for adding a new menu access.')
        dlg_sec = uma.be.icon(attr=uma.el['icon main_dialog'], attr_partial=False).xpath
        btn_add = uma.be.button(ui_name=uma.el['button def_add'], section=dlg_sec)
        btn_add.click(1)
        
        self.step.genStep('Input name for new access.')
        bdc = uma.be.icon(attr=uma.el['icon body_dlg_cal'], attr_partial=False)
        bdc_sec = bdc.xpath
        name1 = genRandomChar('alphabet',6)
        uma.be.inputbox(ui_name=uma.el['inputbox name'], section=bdc_sec).set(name1)
        
        self.step.genStep('Click OK and verify success message for saving this list is poped out.')
        uma.be.button(ui_name=uma.el['button cal_ok'], section=bdc_sec).click(0.6)
        assert_true(uma.be.text(ui_name=uma.el['text save_list_ok']).is_displayed())
        uma.be.icon(attr=uma.be.el['common_element']['icon msg_close']).click()
        
        self.step.genStep('Verify the new access is added to list.')
        acc_list = uma.be.select(ui_name=uma.el['select def_mal'], section=dlg_sec)
        assert_true(name1 in acc_list.options)
        
        self.step.genStep('Add another list.')
        btn_add.click(2)
        name2 = genRandomChar('alphabet',6)
        uma.be.inputbox(ui_name=uma.el['inputbox name'], section=bdc_sec).set(name2)
        uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_dashboard'], section=uma.el['text cal_summary']).set(True)
        uma.be.button(ui_name=uma.be.el['gms_main_menu']['link administration'], section=bdc_sec).click(0.5)
        uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_datetime'], section=uma.el['text cal_general']).set(True)
        
        self.step.genStep('Click OK and verify success message for saving this list is poped out.')
        uma.be.button(ui_name=uma.el['button cal_ok'], section=bdc_sec).click(0.6)
        assert_true(uma.be.text(ui_name=uma.el['text save_list_ok']).is_displayed())
        uma.be.icon(attr=uma.be.el['common_element']['icon msg_close']).click()
        
        self.step.genStep('Verify the new access is added to list.')
        time.sleep(3)
        acc_list = uma.be.select(ui_name=uma.el['select def_mal'], section=dlg_sec)
        acc_opts = acc_list.options
        assert_true(name1 in acc_opts and name2 in acc_opts)
        
        self.step.genStep('Click button "%s" and verify the two new access can be selected in the new record.' % uma.el['button def_add_user'])
        uma.be.button(ui_name=uma.el['button def_add_user'], section=dlg_sec).click(0.5)
        uma.tb.select(column=uma.el['table mtn'])
        rec_opts = uma.be.select(ui_name='', section=uma.el['table mtn']).options
        assert_true(name1 in rec_opts and name2 in rec_opts)
        
        self.step.genStep('Verify the two new access can be selected for "%s".' % uma.el['select def_dmum'])
        dmum = uma.be.select(ui_name=uma.el['select def_dmum'], section=dlg_sec)
        dmum_opts = dmum.options
        assert_true(name1 in dmum_opts and name2 in dmum_opts)
        
        #Verify edit function.
        self.step.genStep('Edit menu accesses "%s".' % name2)
        acc_list.set(name2)
        btn_edit = uma.be.button(ui_name=uma.el['button def_edit'], section=dlg_sec)
        btn_edit.click(1.5)
        uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_dashboard'], section=uma.el['text cal_summary']).set(False)
        uma.be.button(ui_name=uma.be.el['gms_main_menu']['link administration'], section=bdc_sec).click(0.5)
        uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_datetime'], section=uma.el['text cal_general']).set(False)
        
        self.step.genStep('Click OK and verify success message for saving this list is poped out.')
        uma.be.button(ui_name=uma.el['button cal_ok'], section=bdc_sec).click(1)
        assert_true(uma.be.text(ui_name=uma.el['text save_list_ok']).is_displayed())
        uma.be.icon(attr=uma.be.el['common_element']['icon msg_close']).click()
       
        self.step.genStep('Edit menu accesses "%s".' % name1)
        acc_list.set(name1)
        btn_edit.click(1.5)
        uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_dashboard'], section=uma.el['text cal_summary']).set(True)
        uma.be.button(ui_name=uma.be.el['gms_main_menu']['link administration'], section=bdc_sec).click(0.5)
        uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_datetime'], section=uma.el['text cal_general']).set(True)
        
        self.step.genStep('Click OK and verify success message for saving this list is poped out.')
        uma.be.button(ui_name=uma.el['button cal_ok'], section=bdc_sec).click(0.6)
        assert_true(uma.be.text(ui_name=uma.el['text save_list_ok']).is_displayed())
        uma.be.icon(attr=uma.be.el['common_element']['icon msg_close']).click()
        
        self.step.genStep('Switch menu access to "%s" and verify it has been edited.' % name2)
        acc_list.set(name2)
        btn_edit.click(1.5)
        assert_false(uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_dashboard'], section=uma.el['text cal_summary']).value)
        uma.be.button(ui_name=uma.be.el['gms_main_menu']['link administration'], section=bdc_sec).click(0.5)
        assert_false(uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_datetime'], section=uma.el['text cal_general']).value)
        uma.be.button(ui_name=uma.el['button cal_ok'], section=bdc_sec).click(1)
        
        self.step.genStep('Switch menu access to "%s" and verify it has been edited.' % name1)
        acc_list.set(name1)
        btn_edit.click(1.5)
        assert_true(uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_dashboard'], section=uma.el['text cal_summary']).value)
        uma.be.button(ui_name=uma.be.el['gms_main_menu']['link administration'], section=bdc_sec).click(0.5)
        assert_true(uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_datetime'], section=uma.el['text cal_general']).value)
        
        self.step.genStep('Reedit it and click cancel.')
        uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_datetime'], section=uma.el['text cal_general']).set(False)
        uma.be.button(ui_name=uma.be.el['gms_main_menu']['link monitoring'], section=bdc_sec).click(0.5)
        uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_dashboard'], section=uma.el['text cal_summary']).set(False)
        uma.be.button(ui_name=uma.el['button cal_cancel'], section=bdc_sec).click(1)
        
        self.step.genStep('Verify this menu access is not changed.')
        btn_edit.click(1.5)
        assert_true(uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_dashboard'], section=uma.el['text cal_summary']).value)
        uma.be.button(ui_name=uma.be.el['gms_main_menu']['link administration'], section=bdc_sec).click(0.5)
        assert_true(uma.be.checkbox(ui_name=uma.be.el['gms_main_menu']['link tabs_datetime'], section=uma.el['text cal_general']).value)
        uma.be.button(ui_name=uma.el['button cal_cancel'], section=bdc_sec).click(1)
        
        #Verify delete function.
        self.step.genStep('Click button delete to delete menu access "%s".' % name1)
        acc_list.set(name1)
        btn_del = uma.be.button(ui_name=uma.el['button def_del'], section=dlg_sec)
        btn_del.click(1.5)
        
        self.step.genStep('Click cancel and verify this menu access is not deleted.')
        #btn_set_sec = uma.be.icon(attr=uma.be.el['common_element']['icon btn_set'], attr_partial=False).xpath
        uma.be.button(ui_name=uma.el['button def_cancel'], section=uma.el['text dmc_title']).click(1)
        assert_true(name1 in acc_list.options)
        
        while btn_del.is_enabled():
            self.step.genStep('Delete menu accesses "%s".' % acc_list.value)
            btn_del.click(1.5)
            uma.be.button(ui_name=uma.el['button def_del'], section=uma.el['text dmc_title']).click(0.6)
            self.step.genStep('Verify mesage for deleting successfully is showed.')
            assert_true(uma.be.text(ui_name=uma.el['text del_list_ok']).is_displayed())
            uma.be.icon(attr=uma.be.el['common_element']['icon msg_close']).click(1)

        self.step.genStep('Verify all menu accesses are really deleted.')
        assert_equal([], acc_list.options)
        assert_equal([''], dmum.options)
        uma.be.button(ui_name=uma.el['button def_close'], section=dlg_sec).click(1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
