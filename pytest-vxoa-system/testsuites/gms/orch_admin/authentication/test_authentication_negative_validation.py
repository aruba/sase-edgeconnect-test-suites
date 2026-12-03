import lab_credentials
import pytest
from api.common.gms_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.gms_admin_auth,
    pytest.mark.test_authentication_negative_validation
]
class TestAuthNegValidate(unittest.TestCase):
    """
    Negative validation test on page remote authentication.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def __verifyButtonsStatus(self, btns, num=1):
        for btn in btns:
            if num >= 1:
                assert_false(btn.is_enabled())
                num -= 1
            else:
                assert_true(btn.is_enabled())
    
    def test_AuthNegValidate(self):
        self.step.genStep('Open web page "Remote Authentication".')
        menu = Menu()
        menu.open(menu.el['link gms_administration'], menu.el['link ga_authentication'])
        
        self.step.genStep('Click radio button "Local Only" and save.')
        self.auth = auth = Authentication()
        local_rdbtn = auth.be.radiobutton(ui_name=auth.el['text def_local_mode'], axes='preceding-sibling')
        local_rdbtn.click()
        btn_save = auth.be.button(ui_name=auth.el['button save'])
        btn_save.click()
        auth.waitWaitingDialogInvisiable()
        
        self.step.genStep('Click radio button "RADIUS".')
        radius_rdbtn = auth.be.radiobutton(ui_name=auth.el['text def_radius_mode'], axes='preceding-sibling')
        radius_rdbtn.click()
        
        self.step.genStep('Verify error message "%s" is shown.' % auth.el['text err_msg_invalid_port'])
        assert_true(auth.be.text(ui_name=auth.el['text err_msg_invalid_port']).is_displayed())
        
        self.step.genStep('Verify button "Save" is disabled, and buttons "Cancel" and "Close" are enabled.')
        btn_cancel = auth.be.button(ui_name=auth.el['button cancel'])
        self.__verifyButtonsStatus([btn_save, btn_cancel])
        
        invalid_port = ['0', '65536', '1khl', genRandomChar(length=4), '']
        normal_port = '1812'
        delay_time = 1.5
        pri_port = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=2, section=auth.el['text def_dialog_title'])
        
        self.step.genStep('Input "1812" to port field.')
        pri_port.set(normal_port + '\ue007')
        time.sleep(delay_time)
        
        self.step.genStep('Verify error message "%s" is displayed.' % auth.el['text err_msg_require_ip'])
        assert_true(auth.be.text(ui_name=auth.el['text err_msg_require_ip']).is_displayed())
        
        self.step.genStep('Verify button "Save" is disabled, and buttons "Cancel" and "Close" are enabled.')
        self.__verifyButtonsStatus([btn_save, btn_cancel])
        
        for port in invalid_port:
            self.step.genStep('Input invalid port "%s".' % port)
            pri_port.set(port + '\ue007')
            time.sleep(delay_time)
            self.step.genStep('Verify error message "%s" is displayed.' % auth.el['text err_msg_invalid_port'])
            assert_true(auth.be.text(ui_name=auth.el['text err_msg_invalid_port']).is_displayed())
            self.step.genStep('Verify button "Save" is disabled, and buttons "Cancel" and "Close" are enabled.')
            self.__verifyButtonsStatus([btn_save, btn_cancel])
            self.step.genStep('Input "1812" to port field.')
            pri_port.set(normal_port + '\ue007')
            time.sleep(delay_time)
            self.step.genStep('Verify error message "%s" is displayed.' % auth.el['text err_msg_require_ip'])
            assert_true(auth.be.text(ui_name=auth.el['text err_msg_require_ip']).is_displayed())
            self.step.genStep('Verify button "Save" is disabled, and buttons "Cancel" and "Close" are enabled.')
            self.__verifyButtonsStatus([btn_save, btn_cancel])
        
        #self.step.genStep('Input a normal IP 10.10.10.10.')
        normal_ip = (lab_credentials.get('ip_1095'))
        pri_ip = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=1, section=auth.el['text def_dialog_title'])
        #pri_ip.set(normal_ip + u'\ue007')
        #time.sleep(delay_time)
        
        #self.step.genStep('Verify error message "%s" is displayed.' % auth.el['text err_msg_require_key'])
        #assert_true(auth.be.text(ui_name=auth.el['text err_msg_require_key']).is_displayed())
        
        #self.step.genStep('Verify button "Save" is disabled, and buttons "Cancel" and "Close" are enabled.')
        #self.__verifyButtonsStatus([btn_save, btn_cancel, btn_close])
        
        host = genRandomChar(str_type='spec_char', length=random.randint(6, 12))
        self.step.genStep('Input invalid host name "%s".' % host)
        pri_ip.set(host + '\ue007')
        time.sleep(delay_time)
        
        self.step.genStep('Verify error message "%s" is displayed.' % auth.el['text err_msg_invalid_host'])
        assert_true(auth.be.text(ui_name=auth.el['text err_msg_invalid_host']).is_displayed())
        
        self.step.genStep('Verify button "Save" is disabled, and buttons "Cancel" and "Close" are enabled.')
        self.__verifyButtonsStatus([btn_save, btn_cancel])
        
        host = genRandomChar(str_type='alphabet', length=random.randint(10, 12))
        self.step.genStep('Input a host name "%s" which is not registered.' % host)
        pri_ip.set(host + '\ue007')
        time.sleep(delay_time)
        
        #self.step.genStep('Verify error message "%s" is displayed.' % auth.el['text err_msg_require_key'])
        #assert_true(auth.be.text(ui_name=auth.el['text err_msg_require_key']).is_displayed())
        
        #self.step.genStep('Verify button "Save" is disabled, and buttons "Cancel" and "Close" are enabled.')
        #self.__verifyButtonsStatus([btn_save, btn_cancel, btn_close])
        
        self.step.genStep('Input the key.')
        key_val = genRandomChar(length=random.randint(6, 12))
        pri_key = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=3, section=auth.el['text def_dialog_title'])
        pri_key.set(key_val + '\ue007')
        time.sleep(delay_time)
        
        self.step.genStep('Verify all the buttons are enabled.')
        self.__verifyButtonsStatus([btn_save, btn_cancel], num=0)
        
        err_msg = auth.el['text err_msg_not_register_host'] + ' ' + host
        self.step.genStep('Click save button and verify error message "%s" is displayed.' % err_msg)
        btn_save.click()
        auth.waitWaitingDialogInvisiable()
        assert_true(auth.be.text(ui_name=err_msg).is_displayed())
        menu.open(menu.el['link gms_administration'], menu.el['link ga_authentication'])
        
        self.step.genStep('Verify buttons "Save" and "Cancel" are disabled, and "Close" is enabled.')
        btn_save = auth.be.button(ui_name=auth.el['button save'])
        btn_cancel = auth.be.button(ui_name=auth.el['button cancel'])
        self.__verifyButtonsStatus([btn_save, btn_cancel], num=2)
        
        radius_rdbtn = auth.be.radiobutton(ui_name=auth.el['text def_radius_mode'], axes='preceding-sibling')
        radius_rdbtn.click()
        pri_ip = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=1, section=auth.el['text def_dialog_title'])
        pri_ip.set(normal_ip + '\ue007')
        time.sleep(delay_time)
        btn_save.click(1)
        
        self.step.genStep('Close the dialog and reopen.')
        auth.waitWaitingDialogInvisiable()
        auth.be.icon(attr=auth.el['icon close'], ignore_hidden=True).click(1)
        menu.open(menu.el['link gms_administration'], menu.el['link ga_authentication'])
        
        self.btn_save = btn_save = auth.be.button(ui_name=auth.el['button save'])
        btn_cancel = auth.be.button(ui_name=auth.el['button cancel'])
        invalid_port = ['0', '65536', '1khl', genRandomChar(length=4)]
        sec_port = auth.be.inputbox(ui_name=auth.el['text def_sec_server'], num=2, section=auth.el['text def_dialog_title'])
        radius_rdbtn = auth.be.radiobutton(ui_name=auth.el['text def_radius_mode'], axes='preceding-sibling')
        radius_rdbtn.click()
        pri_ip = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=1, section=auth.el['text def_dialog_title'])
        pri_ip.set(normal_ip + '\ue007')
        pri_port = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=2, section=auth.el['text def_dialog_title'])
        pri_port.set(normal_port + '\ue007')
        
        for port in invalid_port:
            self.step.genStep('Input invalid port "%s".' % port)
            sec_port.set(port + '\ue007')
            time.sleep(delay_time)
            self.step.genStep('Verify error message "%s" is displayed.' % auth.el['text err_msg_invalid_port'])
            assert_true(auth.be.text(ui_name=auth.el['text err_msg_invalid_port']).is_displayed())
            self.step.genStep('Verify button "Save" is disabled, and buttons "Cancel" and "Close" are enabled.')
            self.__verifyButtonsStatus([btn_save, btn_cancel])
            self.step.genStep('Clear the port field.')
            sec_port.set('\ue007')
            time.sleep(delay_time)
            self.step.genStep('Verify all the buttons are enabled.')
            self.__verifyButtonsStatus([btn_save, btn_cancel], num=0)
        
        self.step.genStep('Configure correct values to the port and key of second server.')
        sec_port.set(normal_port + '\ue007')
        time.sleep(delay_time)
        auth.be.inputbox(ui_name=auth.el['text def_sec_server'], num=3, section=auth.el['text def_dialog_title']).set(key_val + '\ue007')
        time.sleep(delay_time)
        
        self.step.genStep('Input a host "%s" name which is not registered.' % host)
        sec_ip = auth.be.inputbox(ui_name=auth.el['text def_sec_server'], num=1, section=auth.el['text def_dialog_title'])
        sec_ip.set(host + '\ue007')
        time.sleep(delay_time)
        
        err_msg = auth.el['text err_msg_not_register_host_sec'] + ' ' + host
        self.step.genStep('Click save button and verify error message "%s" is displayed.' % err_msg)
        btn_save.click()
        auth.waitWaitingDialogInvisiable()
        assert_true(auth.be.text(ui_name=err_msg).is_displayed())
        
        self.step.genStep('Verify buttons "Save" and "Cancel" are disabled, and "Close" are enabled.')
        self.__verifyButtonsStatus([btn_save, btn_cancel], num=2)
        
        self.step.genStep('Set the privilege to the same level.')
        menu.open(menu.el['link gms_administration'], menu.el['link ga_authentication'])
        self.btn_save = btn_save = auth.be.button(ui_name=auth.el['button save'])
        btn_cancel = auth.be.button(ui_name=auth.el['button cancel'])
        sec_port = auth.be.inputbox(ui_name=auth.el['text def_sec_server'], num=2, section=auth.el['text def_dialog_title'])
        radius_rdbtn = auth.be.radiobutton(ui_name=auth.el['text def_radius_mode'], axes='preceding-sibling')
        radius_rdbtn.click()
        pri_ip = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=1, section=auth.el['text def_dialog_title'])
        pri_ip.set(normal_ip + '\ue007')
        pri_port = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=2, section=auth.el['text def_dialog_title'])
        pri_port.set(normal_port + '\ue007')
        sec_ip = auth.be.inputbox(ui_name=auth.el['text def_sec_server'], num=1, section=auth.el['text def_dialog_title'])
        sec_ip.set((lab_credentials.get('ip_2422')) + '\ue007')
        self.sel_sup_pri = sel_sup_pri = auth.be.select(ui_name=auth.el['text def_sup_pri'], axes='following', section=auth.el['text def_dialog_title'])
        self.sel_man_pri = sel_man_pri = auth.be.select(ui_name=auth.el['text def_man_pri'], axes='following', section=auth.el['text def_dialog_title'])
        self.sel_mon_pri = sel_mon_pri = auth.be.select(ui_name=auth.el['text def_mon_pri'], axes='following', section=auth.el['text def_dialog_title'])
        level1 = '8'
        sel_sup_pri.set(level1)
        sel_man_pri.set(level1)
        sel_mon_pri.set(level1)
        
        self.step.genStep('Click save and verify error message %s is popped out.' % auth.el['text err_msg_invalid_pri'])
        btn_save.click()
        auth.waitWaitingDialogInvisiable()
        assert_true(auth.be.text(ui_name=auth.el['text err_msg_invalid_pri']).is_displayed())
        auth.be.icon(attr=auth.el['icon btn_close']).click(0.5)
        
        self.step.genStep('Set the privilege not follow the rule: Super User > Manager > Monitor')
        menu.open(menu.el['link gms_administration'], menu.el['link ga_authentication'])
        self.btn_save = btn_save = auth.be.button(ui_name=auth.el['button save'])
        radius_rdbtn = auth.be.radiobutton(ui_name=auth.el['text def_radius_mode'], axes='preceding-sibling')
        radius_rdbtn.click()
        pri_ip = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=1, section=auth.el['text def_dialog_title'])
        pri_ip.set(normal_ip + '\ue007')
        pri_port = auth.be.inputbox(ui_name=auth.el['text def_pri_server'], num=2, section=auth.el['text def_dialog_title'])
        pri_port.set(normal_port + '\ue007')
        self.sel_sup_pri = sel_sup_pri = auth.be.select(ui_name=auth.el['text def_sup_pri'], axes='following', section=auth.el['text def_dialog_title'])
        self.sel_man_pri = sel_man_pri = auth.be.select(ui_name=auth.el['text def_man_pri'], axes='following', section=auth.el['text def_dialog_title'])
        self.sel_mon_pri = sel_mon_pri = auth.be.select(ui_name=auth.el['text def_mon_pri'], axes='following', section=auth.el['text def_dialog_title'])
        
        while True:
            sup_level = random.randint(0, 15)
            man_level = random.randint(0, 15)
            mon_level = random.randint(0, 15)
            if sup_level <= man_level or man_level <= mon_level:
                break
        sel_sup_pri.set(str(sup_level))
        sel_man_pri.set(str(man_level))
        sel_mon_pri.set(str(mon_level))
        
        self.step.genStep('Click save and verify error message %s is popped out.' % auth.el['text err_msg_invalid_pri'])
        btn_save.click()
        auth.waitWaitingDialogInvisiable()
        assert_true(auth.be.text(ui_name=auth.el['text err_msg_invalid_pri']).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
