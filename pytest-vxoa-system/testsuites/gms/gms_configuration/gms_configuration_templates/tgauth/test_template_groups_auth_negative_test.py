import lab_credentials
import pytest
from api.common.gms_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgauth,
    pytest.mark.TestTGAuthNegValidation
]
class TestTGAuthNegValidation(unittest.TestCase):
    """
    Negative validation test on authentication template.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.step.genStep('Open "Templates" tab.')
    
    def test_TGAuthNegValidation(self):
        self.step.genStep('Creat a new template group.')
        self.tg = tg = TemplateGroups()
        menu = Menu()
        menu.open(tg.menu_nav[0], tg.menu_nav[1])
        ens = tg.be.el['gms_template_auth']
        self.tgels = tgels = tg.be.el['gms_templates']
        tg.tb(index=ens['text radius_server_table_header_server'])
        tg.ta_tb = tg.tb(table=ens['text tacacs_server_title'], index=ens['text tacacs_server_table_header_server'])
        temp = genRandomChar("alphabet", 8)
        tg.addTempGroup(temp)
        
        self.step.genStep("Switch to '%s' template." % tgels["link tn_auth_radius_tacacs"])
        tg.switchTemplate(tgels["link tn_auth_radius_tacacs"])
        
        self.step.genStep('Click "Add" button to add a radius server.')
        btn_save = tg.be.button(ui_name=tgels['button save'])
        btn_cancel = tg.be.button(ui_name=tgels['button cancel'])
        btn_save_as = tg.be.button(ui_name=tgels['button saveas'])
        sect_radius = tg.be.icon(attr=ens['section radius']).loc
        btn_add_radius = tg.be.button(ui_name=ens['button radius_server_add'], section=sect_radius)
        btn_add_tacacs = tg.be.button(ui_name=ens['button tacacs_server_add'], section=tg.be.icon(attr=ens['section tacacs']).loc)
        btn_add_radius.click()
        gnl_key = genRandomChar(length=10)
        rs_key_name = ens['text radius_server_table_header_key']
        ts_key_name = ens['text tacacs_server_table_header_key']
        tg.tb.set(value = {rs_key_name:gnl_key})
        
        timeout = ens['text radius_server_table_header_timeout']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % timeout)
        neg_less = int(self.drive_data['timeout_range'][0]) - 1
        neg_bigger = int(self.drive_data['timeout_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        neg_vals = {}
        err_msg = ens['text invalid_timeout']
        neg_vals.update({timeout:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['radius_server_def'][3]]}})
        
        svr_ip = ens['text radius_server_table_header_server']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % svr_ip)
        err_msg1 = ens['text invalid_server_ip']
        err_msg2 = ens['text invalid_multicast_ip']
        err_msg3 = ens['text invalid_loopback_ip']
        neg_vals.update({svr_ip:{err_msg1:self.drive_data['invalid_server_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg2:self.drive_data['multicast_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg3:self.drive_data['loopback_ip'] + [(lab_credentials.get('ip_1095'))]}})
        
        retries = ens['text radius_server_table_header_retries']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % retries)
        neg_less = int(self.drive_data['retry_range'][0]) - 1
        neg_bigger = int(self.drive_data['retry_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        err_msg = ens['text invalid_retry']
        neg_vals.update({retries:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['radius_server_def'][4]]}})
        
        port = ens['text radius_server_table_header_port']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % port)
        neg_less = int(self.drive_data['port_range'][0]) - 1
        neg_bigger = int(self.drive_data['port_range'][1]) + 1
        err_msg1 = ens['text invalid_port']
        err_msg2 = ens['text invalid_port_range']
        neg_vals.update({port:{err_msg1:[genRandomChar(length=1), '\ue007'] + [self.drive_data['radius_server_def'][1]], \
                                err_msg2:[neg_less, neg_bigger] + [self.drive_data['radius_server_def'][1]]}})
        
        for field, vals in list(neg_vals.items()):
            for msg, tds in list(vals.items()):
                good_val = tds.pop()
                for td in tds:
                    self.step.genStep('Use test data %s to set field %s in radius table.' % (td, field))
                    tg.tb.set(value = {field:td})
                    self.step.genStep('Verify the error message is displayed and right.')
                    assert_true(tg.be.text(ui_name=msg).is_displayed())
                    self.step.genStep('Verify button "Cancel" is enabled.')
                    assert_true(btn_cancel.is_enabled())
                    self.step.genStep('Verify buttons "Add", "Save" and "Save As" are disabled.')
                    assert_false(btn_add_radius.is_enabled())
                    assert_false(btn_add_tacacs.is_enabled())
                    assert_false(btn_save.is_enabled())
                    assert_false(btn_save_as.is_enabled())
                    self.step.genStep('Fill a correct value "%s" to the field %s.' % (good_val, field))
                    tg.tb.set(value = {field:good_val})
                    self.step.genStep('Verify the error message is disappeared.')
                    assert_false(tg.be.icon(attr=ens['icon msg_txt_id']).is_displayed())
        
        timeout = ens['text tacacs_server_table_header_timeout']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % timeout)
        neg_less = int(self.drive_data['timeout_range'][0]) - 1
        neg_bigger = int(self.drive_data['timeout_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        neg_vals = {}
        err_msg = ens['text invalid_timeout']
        neg_vals.update({timeout:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['tacacs_server_def'][4]]}})
        
        svr_ip = ens['text tacacs_server_table_header_server']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % svr_ip)
        err_msg1 = ens['text invalid_server_ip']
        err_msg2 = ens['text invalid_multicast_ip']
        err_msg3 = ens['text invalid_loopback_ip']
        neg_vals.update({svr_ip:{err_msg1:self.drive_data['invalid_server_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg2:self.drive_data['multicast_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg3:self.drive_data['loopback_ip'] + [(lab_credentials.get('ip_1095'))]}})
        
        retries = ens['text tacacs_server_table_header_retries']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % retries)
        neg_less = int(self.drive_data['retry_range'][0]) - 1
        neg_bigger = int(self.drive_data['retry_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        err_msg = ens['text invalid_retry']
        neg_vals.update({retries:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['tacacs_server_def'][5]]}})
        
        port = ens['text tacacs_server_table_header_port']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % port)
        neg_less = int(self.drive_data['port_range'][0]) - 1
        neg_bigger = int(self.drive_data['port_range'][1]) + 1
        err_msg1 = ens['text tacacs_invalid_port']
        err_msg2 = ens['text invalid_port_range']
        neg_vals.update({port:{err_msg1:[genRandomChar(length=1), '\ue007'] + [self.drive_data['tacacs_server_def'][1]], \
                                err_msg2:[neg_less, neg_bigger] + [self.drive_data['tacacs_server_def'][1]]}})
        
        self.step.genStep('Click "Add" button to add a tacacs+ server.')
        btn_add_tacacs.click()
        tg.ta_tb.set(value = {ts_key_name:gnl_key})
        
        for field, vals in list(neg_vals.items()):
            for msg, tds in list(vals.items()):
                good_val = tds.pop()
                for td in tds:
                    self.step.genStep('Use test data %s to set field %s in tacacs table.' % (td, field))
                    tg.ta_tb.set(value = {field:td})
                    self.step.genStep('Verify the error message is displayed and right.')
                    assert_true(tg.be.text(ui_name=msg).is_displayed())
                    self.step.genStep('Verify button "Cancel" is enabled.')
                    assert_true(btn_cancel.is_enabled())
                    self.step.genStep('Verify buttons "Add", "Save" and "Save As" are disabled.')
                    assert_false(btn_add_radius.is_enabled())
                    assert_false(btn_add_tacacs.is_enabled())
                    assert_false(btn_save.is_enabled())
                    assert_false(btn_save_as.is_enabled())
                    self.step.genStep('Fill a correct value "%s" to the field %s.' % (good_val, field))
                    tg.ta_tb.set(value = {field:good_val})
                    self.step.genStep('Verify the error message is disappeared.')
                    assert_false(tg.be.icon(attr=ens['icon msg_txt_id']).is_displayed())
        
        sect_order = tg.be.icon(attr=ens['section order']).loc        
        order_first_sel = tg.be.select(ui_name=ens['select auth_order_first'], axes='following-sibling', section=sect_order)
        order_sec_sel = tg.be.select(ui_name=ens['select auth_order_second'], axes='following-sibling', section=sect_order)
        order_third_sel = tg.be.select(ui_name=ens['select auth_order_third'], axes='following-sibling', section=sect_order)
        first_opts = list(self.drive_data['auth_order_first'])
        local_opt = first_opts.pop(0)
        sec_opts = list(self.drive_data['auth_order_second'])
        sec_opts.pop(1)
        third_opts = list(self.drive_data['auth_order_third'])
        third_opts.pop(1)
        for first_opt in first_opts:
            order_first_sel.set(first_opt)
            for sec_opt in sec_opts:
                order_sec_sel.set(sec_opt)
                for third_opt in third_opts:
                    self.step.genStep('Set the authentication order as "%s", "%s"  "%s".' % (first_opt, sec_opt, third_opt))
                    order_third_sel.set(third_opt)
                    self.step.genStep('Verify an error message is popped out to show that at least one of the authentication methods must be local.')
                    assert_true(tg.be.text(ui_name=ens['text invalid_order']).is_displayed())
                    self.step.genStep('Verify button "Cancel" is enabled.')
                    assert_true(btn_cancel.is_enabled())
                    self.step.genStep('Verify buttons "Add", "Save" and "Save As" are disabled.')
                    assert_false(btn_add_radius.is_enabled())
                    assert_false(btn_add_tacacs.is_enabled())
                    assert_false(btn_save.is_enabled())
                    assert_false(btn_save_as.is_enabled())
                    self.step.genStep('Set an authentication method to local to clear the error.')
                    order_third_sel.set(local_opt)
                    assert_false(tg.be.icon(attr=ens['icon msg_txt_id']).is_displayed())
        
        self.step.genStep('Add another radius server and change the ip and port to the same one as previous server.')
        btn_add_radius.click()
        tg.tb.set(value = {rs_key_name:gnl_key})
        tg.tb.set(value={ens['text radius_server_table_header_server']:(lab_credentials.get('ip_1095'))})
        
        self.step.genStep('Verify a correct error message is popped out.')
        assert_true(tg.be.text(ui_name=ens['text reduplicate_ip1_port']).is_displayed())
        
        self.step.genStep('Verify button "Cancel" is enabled.')
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Verify buttons "Add", "Save" and "Save As" are disabled.')
        assert_false(btn_add_radius.is_enabled())
        assert_false(btn_add_tacacs.is_enabled())
        assert_false(btn_save.is_enabled())
        assert_false(btn_save_as.is_enabled())
        tg.tb.delete()
        
        self.step.genStep('Add another tacacs server and change the ip and port to the same one as previous server')
        btn_add_tacacs.click()
        tg.ta_tb.set(value = {ts_key_name:gnl_key})
        tg.ta_tb.set(value={svr_ip:(lab_credentials.get('ip_1095'))})
        
        self.step.genStep('Verify a correct error message is popped out.')
        assert_true(tg.be.text(ui_name=ens['text tacacs_reduplicate_ip1_port']).is_displayed())
        
        self.step.genStep('Verify button "Cancel" is enabled.')
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Verify buttons "Add", "Save" and "Save As" are disabled.')
        assert_false(btn_add_radius.is_enabled())
        assert_false(btn_add_tacacs.is_enabled())
        assert_false(btn_save.is_enabled())
        assert_false(btn_save_as.is_enabled())
        
    def tearDown(self):
        try:
            self.step.genStep('Delete the template group.')
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
