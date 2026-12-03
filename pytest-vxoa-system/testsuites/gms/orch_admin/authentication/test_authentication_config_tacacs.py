import pytest
from api.common.gms_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.gms_admin_auth,
    pytest.mark.test_authentication_config_tacacs
]
class TestAuthConfigTACACS(unittest.TestCase):
    """
    Verify remote authentication can be set to tacacs correctly.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def __correctSaveSetting(self, auth):
        self.step.genStep('Verify buttons "Save" and "Cancel" are enabled.')
        time.sleep(1.5)
        assert_true(self.btn_save.is_enabled())
        assert_true(self.btn_cancel.is_enabled())
        
        self.step.genStep('Click save button and verify configuration is saved successfully.')
        self.btn_save.click(2)
        auth.waitWaitingDialogInvisiable()
        assert_true(auth.be.text(ui_name=auth.el['text successful_msg']).is_displayed())
        self.menu.open(self.menu.el['link gms_administration'], self.menu.el['link ga_authentication'])
        self.btn_save = auth.be.button(ui_name=auth.el['button save'])
        self.btn_cancel = auth.be.button(ui_name=auth.el['button cancel'])
        self.local_rdbtn = auth.be.radiobutton(ui_name=auth.el['text def_local_mode'], axes='preceding-sibling')
        self.tacacs_rdbtn = auth.be.radiobutton(ui_name=auth.el['text def_tacacs_mode'], axes='preceding-sibling')
        self.sel_sup_pri = auth.be.select(ui_name=auth.el['text def_sup_pri'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        self.sel_man_pri = auth.be.select(ui_name=auth.el['text def_man_pri'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        self.sel_mon_pri = auth.be.select(ui_name=auth.el['text def_mon_pri'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        self.sel_auth_type = auth.be.select(ui_name=auth.el['text def_auth_type'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        self.sel_auth_order = auth.be.select(ui_name=auth.el['text def_auth_order'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        self.pri_ip = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=1, section=auth.el['text def_dialog_title'])
        self.pri_port = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=2, section=auth.el['text def_dialog_title'])
        self.pri_key = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=3, section=auth.el['text def_dialog_title'])
        self.sec_ip = auth.be.inputbox(ui_name=auth.el['text def_sec_server'], num=1, section=auth.el['text def_dialog_title'])
        self.sec_port = auth.be.inputbox(ui_name=auth.el['text def_sec_server'], num=2, section=auth.el['text def_dialog_title'])
        self.sec_key = auth.be.inputbox(ui_name=auth.el['text def_sec_server'], num=3, section=auth.el['text def_dialog_title'])
        
        self.step.genStep('Verify buttons "Save" and "Cancel" are disabled.')
        assert_false(self.btn_save.is_enabled())
        assert_false(self.btn_cancel.is_enabled())
    
    def test_AuthConfigTACACS(self):
        self.step.genStep('Open web page "Remote Authentication".')
        self.menu = Menu()
        self.menu.open(self.menu.el['link gms_administration'], self.menu.el['link ga_authentication'])
        time.sleep(5)
        
        self.step.genStep('Select radio button "TACACS" and then select radio button "Local Only".')
        self.auth = auth = Authentication()
        self.local_rdbtn = auth.be.radiobutton(ui_name=auth.el['text def_local_mode'], axes='preceding-sibling')
        self.tacacs_rdbtn = auth.be.radiobutton(ui_name=auth.el['text def_tacacs_mode'], axes='preceding-sibling')
        self.tacacs_rdbtn.click()
        self.local_rdbtn.click()
        
        self.step.genStep('Verify all the selectors are disabled.')
        self.sel_sup_pri = auth.be.select(ui_name=auth.el['text def_sup_pri'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        self.sel_man_pri = auth.be.select(ui_name=auth.el['text def_man_pri'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        self.sel_mon_pri = auth.be.select(ui_name=auth.el['text def_mon_pri'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        self.sel_auth_type = auth.be.select(ui_name=auth.el['text def_auth_type'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        self.sel_auth_order = auth.be.select(ui_name=auth.el['text def_auth_order'], axes='following-sibling', section=auth.el['text def_dialog_title'])
        sels = [self.sel_sup_pri, self.sel_man_pri, self.sel_mon_pri, self.sel_auth_type, self.sel_auth_order]
        for sel in sels:
            assert_false(sel.is_enabled())
        
        self.step.genStep('Verify all the inputboxes are disabled.')
        self.pri_ip = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=1, section=auth.el['text def_dialog_title'])
        self.pri_port = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=2, section=auth.el['text def_dialog_title'])
        self.pri_key = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=3, section=auth.el['text def_dialog_title'])
        self.sec_ip = auth.be.inputbox(ui_name=auth.el['text def_sec_server'], num=1, section=auth.el['text def_dialog_title'])
        self.sec_port = auth.be.inputbox(ui_name=auth.el['text def_sec_server'], num=2, section=auth.el['text def_dialog_title'])
        self.sec_key = auth.be.inputbox(ui_name=auth.el['text def_sec_server'], num=3, section=auth.el['text def_dialog_title'])
        input_boxes = [self.pri_ip, self.pri_port, self.pri_key, self.sec_ip, self.sec_port, self.sec_key]
        for input_box in input_boxes:
            assert_false(input_box.is_enabled())
            
        self.btn_save = auth.be.button(ui_name=auth.el['button save'])
        self.btn_cancel = auth.be.button(ui_name=auth.el['button cancel'])
        self.__correctSaveSetting(auth)
        
        self.step.genStep('Select radio button "TACACS".')
        self.tacacs_rdbtn.click()
        
        self.step.genStep('Verify selectors "Authentication Type" and "Authentication Order" are enabled.')
        assert_true(self.sel_auth_type.is_enabled())
        assert_true(self.sel_auth_order.is_enabled())
        
        self.step.genStep('Verify selector "Superuser Privilege", "Network Manager Privilege" and "Network Monitor Privilege" are disabled.')
        for sel in [self.sel_sup_pri, self.sel_man_pri, self.sel_mon_pri]:
            assert_false(sel.is_enabled())
        
        self.step.genStep('Verify all input-boxes are enabled.')
        input_boxes = [self.pri_ip, self.pri_port, self.pri_key, self.sec_ip, self.sec_port, self.sec_key]
        for input_box in input_boxes:
            assert_true(input_box.is_enabled())
        
        self.step.genStep('Change selector "Authentication Type" randomly.')
        auth_type = random.choice(self.drive_data['auth_types'])
        self.sel_auth_type.set(auth_type)
        
        self.step.genStep('Change selector "Authentication Order" randomly.')
        auth_order = random.choice(self.drive_data['auth_orders'])
        self.sel_auth_order.set(auth_order)
        
        self.step.genStep('Set the primary server randomly and make sure  secondary server is empty.')
        port_begin = int(self.drive_data['port_range'][0])
        port_end = int(self.drive_data['port_range'][1])
        self.pri_ip_val = genIpAddr()[0]
        self.pri_port_val = str(random.randint(port_begin, port_end))
        self.pri_key_val = genRandomChar(length=random.randint(6, 12))
        self.pri_ip.set(self.pri_ip_val)
        self.pri_port.set(self.pri_port_val)
        self.pri_key.set(self.pri_key_val)
        self.sec_ip.set('\ue007')
        self.sec_port.set('\ue007')
        self.sec_key.set('\ue007')
        
        self.step.genStep('Verify buttons "Save" and "Cancel" are enabled.')
        time.sleep(1.5)
        assert_true(self.btn_save.is_enabled())
        assert_true(self.btn_cancel.is_enabled())
        
        self.step.genStep('Click button "Cancel".')
        self.btn_cancel.click()
        auth.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the configuration is restored.')
        assert_true(self.local_rdbtn.value)
        sels = [self.sel_sup_pri, self.sel_man_pri, self.sel_mon_pri, self.sel_auth_type, self.sel_auth_order]
        for sel in sels:
            assert_false(sel.is_enabled())
        for input_box in input_boxes:
            assert_false(input_box.is_enabled())
        
        self.step.genStep('Change selector "Authentication Type" randomly.')
        self.tacacs_rdbtn.click()
        self.sel_auth_type.set(auth_type)
        
        self.step.genStep('Change selector "Authentication Order" randomly.')
        self.sel_auth_order.set(auth_order)
        
        self.step.genStep('Set the primary server randomly and make sure  secondary server is empty.')
        self.pri_ip.set(self.pri_ip_val)
        self.pri_port.set(self.pri_port_val)
        self.pri_key.set(self.pri_key_val)
        self.sec_ip.set('\ue007')
        self.sec_port.set('\ue007')
        self.sec_key.set('\ue007')
        
        self.__correctSaveSetting(auth)
        
        self.step.genStep('Configure the second server randomly.')
        self.sec_ip_val = genIpAddr()[0]
        self.sec_port_val = str(random.randint(port_begin, port_end))
        self.sec_key_val = genRandomChar(length=random.randint(6, 12))
        self.sec_ip.set(self.sec_ip_val)
        self.sec_port.set(self.sec_port_val)
        self.sec_key.set(self.sec_key_val)
        time.sleep(5)
        
        self.__correctSaveSetting(auth)
        
        self.step.genStep('Change primary server IP to a host name which is registered with DNS server.')
        self.pri_ip.set(self.drive_data['registered_hosts'][0])
        
        time.sleep(8)
        self.__correctSaveSetting(auth)
        
        self.step.genStep('Select radio button "Local Only" and verify the button "Cancel" is enabled.')
        self.local_rdbtn.click()
        assert_true(self.btn_cancel.is_enabled())
        
        self.step.genStep('Click button "Cancel".')
        self.btn_cancel.click()
        auth.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the configuration is restored.')
        assert_true(self.tacacs_rdbtn.value)
        assert_equal(auth_type, self.sel_auth_type.value)
        assert_equal(auth_order, self.sel_auth_order.value)
        assert_equal([self.drive_data['registered_hosts'][0], self.pri_port_val, self.pri_key_val], [self.pri_ip.value, self.pri_port.value, self.pri_key_val])
        assert_equal([self.sec_ip_val, self.sec_port_val, 'dummy'], [self.sec_ip.value, self.sec_port.value, self.sec_key.value])
        
    def tearDown(self):
        try:
            self.step.genStep('Click radio button "Local Only" and save it to restore the configuration.')
            self.sel_auth_type.set(self.drive_data['auth_types'][0])
            self.sel_auth_order.set(self.drive_data['def_auth_order'][0])
            self.local_rdbtn.click()
            self.btn_save.click()
            self.auth.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
