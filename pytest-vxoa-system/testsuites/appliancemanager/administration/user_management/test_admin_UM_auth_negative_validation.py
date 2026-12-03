import lab_credentials
import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.UM,
    pytest.mark.auth,
    pytest.mark.TestAdminAuthNegValidation
]
class TestAdminAuthNegValidation(unittest.TestCase):
    """
    Negative validation test on authentication page.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_AdminAuthNegValidation(self):
        self.step.genStep('Click "Add" button to add a radius server.')
        aua = AdminUMAuth()
        btn_apply = aua.be.button(ui_name=aua.ens['button apply'])
        btn_cancel = aua.be.button(ui_name=aua.ens['button cancel'])
        btn_add_radius = aua.be.button(ui_name=aua.ens['button def_radius_server_add'])
        btn_add_radius.click()
        aua.tb.set(value = {aua.ens['table radius_server_key']:genRandomChar(length=10)})
        
        timeout = aua.ens['table radius_server_timeout']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % timeout)
        neg_less = int(self.drive_data['timeout_range'][0]) - 1
        neg_bigger = int(self.drive_data['timeout_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        neg_vals = {}
        err_msg = aua.ens['text invalid_timeout']
        neg_vals.update({timeout:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['radius_server_def'][3]]}})
        
        svr_ip = aua.ens['table radius_server_ip']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % svr_ip)
        err_msg1 = aua.ens['text invalid_server_ip']
        err_msg2 = aua.ens['text invalid_multicast_ip']
        err_msg3 = aua.ens['text invalid_loopback_ip']
        neg_vals.update({svr_ip:{err_msg1:self.drive_data['invalid_server_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg2:self.drive_data['multicast_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg3:self.drive_data['loopback_ip'] + [(lab_credentials.get('ip_1095'))]}})
        
        retries = aua.ens['table radius_server_retries']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % retries)
        neg_less = int(self.drive_data['retry_range'][0]) - 1
        neg_bigger = int(self.drive_data['retry_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        err_msg = aua.ens['text invalid_retry']
        neg_vals.update({retries:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['radius_server_def'][4]]}})
        
        port = aua.ens['table radius_server_port']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % port)
        neg_less = int(self.drive_data['port_range'][0]) - 1
        neg_bigger = int(self.drive_data['port_range'][1]) + 1
        err_msg1 = aua.ens['text invalid_port']
        err_msg2 = aua.ens['text invalid_port_range']
        neg_vals.update({port:{err_msg1:[genRandomChar(length=1), '\ue007'] + [self.drive_data['radius_server_def'][1]], \
                                err_msg2:[neg_less, neg_bigger] + [self.drive_data['radius_server_def'][1]]}})
        
        for field, vals in list(neg_vals.items()):
            for msg, tds in list(vals.items()):
                good_val = tds.pop()
                for td in tds:
                    self.step.genStep('Use test data %s to set field %s in radius table.' % (td, field))
                    aua.tb.set(value = {field:td})
                    self.step.genStep('Verify the error message is displayed and right.')
                    assert_true(aua.be.text(ui_name=msg).is_displayed())
                    self.step.genStep('Verify button "Cancel" is enabled.')
                    assert_true(btn_cancel.is_enabled())
                    self.step.genStep('Verify buttons "Add" and "Apply" are disabled.')
                    assert_false(btn_add_radius.is_enabled())
                    assert_false(btn_apply.is_enabled())
                    self.step.genStep('Fill a correct value "%s" to the field %s.' % (good_val, field))
                    aua.tb.set(value = {field:good_val})
                    self.step.genStep('Verify the error message is disappeared.')
                    assert_false(aua.be.icon(attr=aua.ens['icon msg_txt_id']).is_displayed())
        
        timeout = aua.ens['table tacacs_server_timeout']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % timeout)
        neg_less = int(self.drive_data['timeout_range'][0]) - 1
        neg_bigger = int(self.drive_data['timeout_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        neg_vals = {}
        err_msg = aua.ens['text invalid_timeout']
        neg_vals.update({timeout:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['tacacs_server_def'][4]]}})
        
        svr_ip = aua.ens['table tacacs_server_server']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % svr_ip)
        err_msg1 = aua.ens['text invalid_server_ip']
        err_msg2 = aua.ens['text invalid_multicast_ip']
        err_msg3 = aua.ens['text invalid_loopback_ip']
        neg_vals.update({svr_ip:{err_msg1:self.drive_data['invalid_server_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg2:self.drive_data['multicast_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg3:self.drive_data['loopback_ip'] + [(lab_credentials.get('ip_1095'))]}})
        
        retries = aua.ens['table tacacs_server_retries']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % retries)
        neg_less = int(self.drive_data['retry_range'][0]) - 1
        neg_bigger = int(self.drive_data['retry_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        err_msg = aua.ens['text invalid_retry']
        neg_vals.update({retries:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['tacacs_server_def'][5]]}})
        
        port = aua.ens['table tacacs_server_port']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % port)
        neg_less = int(self.drive_data['port_range'][0]) - 1
        neg_bigger = int(self.drive_data['port_range'][1]) + 1
        err_msg1 = aua.ens['text tacacs_invalid_port']
        err_msg2 = aua.ens['text invalid_port_range']
        neg_vals.update({port:{err_msg1:[genRandomChar(length=1), '\ue007'] + [self.drive_data['tacacs_server_def'][1]], \
                                err_msg2:[neg_less, neg_bigger] + [self.drive_data['tacacs_server_def'][1]]}})
        
        self.step.genStep('Click "Add" button to add a tacacs+ server.')
        btn_add_tacacs = aua.be.button(ui_name=aua.ens['button def_tacacs_server_add'], section=aua.be.icon(attr=aua.ens['section tacacs']).loc)
        btn_add_tacacs.click()
        aua.ta_tb.set(value = {aua.ens['table tacacs_server_key']:genRandomChar(length=10)})
        
        for field, vals in list(neg_vals.items()):
            for msg, tds in list(vals.items()):
                good_val = tds.pop()
                for td in tds:
                    self.step.genStep('Use test data %s to set field %s in tacacs table.' % (td, field))
                    aua.ta_tb.set(value = {field:td})
                    self.step.genStep('Verify the error message is displayed and right.')
                    assert_true(aua.be.text(ui_name=msg).is_displayed())
                    self.step.genStep('Verify button "Cancel" is enabled.')
                    assert_true(btn_cancel.is_enabled())
                    self.step.genStep('Verify buttons "Add" and "Apply" are disabled.')
                    assert_false(btn_add_radius.is_enabled())
                    assert_false(btn_apply.is_enabled())
                    self.step.genStep('Fill a correct value "%s" to the field %s.' % (good_val, field))
                    aua.ta_tb.set(value = {field:good_val})
                    self.step.genStep('Verify the error message is disappeared.')
                    assert_false(aua.be.icon(attr=aua.ens['icon msg_txt_id']).is_displayed())
        order_info = aua.be.icon(attr=aua.ens['section auth_content']).xpath
        order_first_sel = aua.be.select(ui_name=aua.ens['select def_auth_order_first'], axes='following-sibling', section=order_info)
        order_sec_sel = aua.be.select(ui_name=aua.ens['select def_auth_order_second'], axes='following-sibling', section=order_info)
        order_third_sel = aua.be.select(ui_name=aua.ens['select def_auth_order_third'], axes='following-sibling', section=order_info)
        first_opts = self.drive_data['auth_order_first']
        local_opt = first_opts.pop(0)
        sec_opts = self.drive_data['auth_order_second']
        sec_opts.pop(1)
        third_opts = self.drive_data['auth_order_third']
        third_opts.pop(1)
        for first_opt in first_opts:
            order_first_sel.set(first_opt)
            for sec_opt in sec_opts:
                order_sec_sel.set(sec_opt)
                for third_opt in third_opts:
                    self.step.genStep('Set the authentication order as "%s", "%s"  "%s".' % (first_opt, sec_opt, third_opt))
                    order_third_sel.set(third_opt)
                    self.step.genStep('Verify an error message is popped out to show that at least one of the authentication methods must be local.')
                    assert_true(aua.be.text(ui_name=aua.ens['text invalid_order']).is_displayed())
                    self.step.genStep('Set an authentication method to local to clear the error.')
                    order_third_sel.set(local_opt)
                    assert_false(aua.be.icon(attr=aua.ens['icon msg_txt_id']).is_displayed())
        
        self.step.genStep('Add another radius server and change the ip and port to the same one as previous server.')
        btn_add_radius.click()
        aua.tb.set(value={aua.ens['table radius_server_ip']:(lab_credentials.get('ip_1095')), aua.ens['table radius_server_key']:genRandomChar(length=10)})
        
        self.step.genStep('Verify a correct error message is popped out.')
        assert_true(aua.be.text(ui_name=aua.ens['text reduplicate_ip1_port']).is_displayed())
        
        self.step.genStep('Verify button "Cancel" is enabled.')
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Verify the buttons "Apply" and "Add" are disabled.')
        assert_false(btn_add_radius.is_enabled())
        assert_false(btn_apply.is_enabled())
        aua.tb.delete()
        
        self.step.genStep('Add another tacacs server and change the ip and port to the same one as previous server')
        btn_add_tacacs.click()
        aua.ta_tb.set(value={svr_ip:(lab_credentials.get('ip_1095')), aua.ens['table tacacs_server_key']:genRandomChar(length=10)})
        
        self.step.genStep('Verify a correct error message is popped out.')
        assert_true(aua.be.text(ui_name=aua.ens['text tacacs_reduplicate_ip1_port']).is_displayed())
        
        self.step.genStep('Verify button "Cancel" is enabled.')
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Verify the buttons "Apply" and "Add" are disabled.')
        assert_false(btn_add_tacacs.is_enabled())
        assert_false(btn_apply.is_enabled())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
