import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.gms_admin_auth,
    pytest.mark.test_authentication_def_view,
    pytest.mark.sanity_test
]
class TestAuthDefView(unittest.TestCase):
    """
    Verify all the elements on page "Remote Authentication" are displayed.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_AuthDefView(self):
        self.step.genStep('Open web page remote "Remote Authentication".')
        menu = Menu()
        menu.open(menu.el['link gms_administration'], menu.el['link ga_authentication'])
        
        self.step.genStep('Verify all the text-elements are displayed.')
        auth = Authentication()
        els_dict = auth.be.dict_filter(auth.el, 'text def')
        for val in list(els_dict.values()):
            assert_true(auth.be.text(ui_name=val, section=auth.el['text def_dialog_title']).is_displayed())
            
        self.step.genStep('Verify all the inputboxes are displayed.')
        for name in [auth.el['text def_pri_server'], auth.el['text def_sec_server']]:
            for index_num in range(1, 4):
                assert_true(auth.be.inputbox(ui_name=name, num=index_num, section=auth.el['text def_dialog_title']).is_displayed())
        
        self.step.genStep('Verify all the radio button are displayed and enabled.')
        rd_btn_names = [auth.el['text def_local_mode'], auth.el['text def_radius_mode'], auth.el['text def_tacacs_mode']]
        for name in rd_btn_names:
            rd_btn = auth.be.radiobutton(ui_name=name, axes='preceding-sibling', section=auth.el['text def_dialog_title'])
            assert_true(rd_btn.is_displayed())
            assert_true(rd_btn.is_enabled())
                
        self.step.genStep('Verify buttons "Save" and "Cancel" are displayed and disabled.')
        btn_save = auth.be.button(ui_name=auth.el['button save'])
        btn_cancel = auth.be.button(ui_name=auth.el['button cancel'])
        assert_true(btn_save.is_displayed())
        assert_true(btn_cancel.is_displayed())
        assert_false(btn_save.is_enabled())
        assert_false(btn_cancel.is_enabled())
        
        self.step.genStep('Verify icon "Close" is displayed and enabled.')
        icon_close = auth.be.button(ui_name=auth.el['button close'], section=auth.el['text def_dialog_title'])
        assert_true(icon_close.is_displayed())
        assert_true(icon_close.is_enabled())
        
        self.step.genStep('Verify selector "%s" is displayed and its options are right.' % auth.el['text def_sup_pri'])
        sel_sup_pri = auth.be.select(ui_name=auth.el['text def_sup_pri'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        assert_true(sel_sup_pri.is_displayed())
        assert_equal(sel_sup_pri.options, self.drive_data['user_privileges'])
        
        self.step.genStep('Verify selector "%s" is displayed and its options are right.' % auth.el['text def_man_pri'])
        sel_man_pri = auth.be.select(ui_name=auth.el['text def_man_pri'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        assert_true(sel_man_pri.is_displayed())
        assert_equal(sel_man_pri.options, self.drive_data['user_privileges'])
        
        self.step.genStep('Verify selector "%s" is displayed and its options are right.' % auth.el['text def_mon_pri'])
        sel_mon_pri = auth.be.select(ui_name=auth.el['text def_mon_pri'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        assert_true(sel_mon_pri.is_displayed())
        assert_equal(sel_mon_pri.options, self.drive_data['user_privileges'])
        
        self.step.genStep('Verify selector "%s" is displayed and its options are right.' % auth.el['text def_auth_type'])
        sel_auth_type = auth.be.select(ui_name=auth.el['text def_auth_type'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        assert_true(sel_auth_type.is_displayed())
        assert_equal(sel_auth_type.options, self.drive_data['auth_types'])
        
        self.step.genStep('Verify selector "%s" is displayed and its options are right.' % auth.el['text def_auth_order'])
        sel_auth_order = auth.be.select(ui_name=auth.el['text def_auth_order'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        assert_true(sel_auth_order.is_displayed())
        assert_equal(sel_auth_order.options, self.drive_data['auth_orders'])
        
        self.step.genStep('Click button close.')
        auth.be.button(ui_name=auth.el['button close'], section=auth.el['text def_dialog_title']).click()
        
        self.step.genStep('Verify the frame of "Remote Authentication" disappears.')
        assert_false(auth.be.icon(attr=auth.el['icon remote_auth_frame']).is_displayed())
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
