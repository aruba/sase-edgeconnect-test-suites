import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_radius_tacacs_report_edit_validation
]
class TestRadiusTacacsReportEditValidation(unittest.TestCase):
    """
    Validations for Auth/RADIUS/TACACS+ - Authentication tab Edit dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.app = ApMgmGlobals.getAppliance()
        self.app_name = self.app['mgmt_addr'] + ' ' + '(' + self.app['name'].upper() + ')'
        self.tree.select(self.app_name)
        self.menu = Menu()
        self.report = AuthTab(False)
        self.report.vel = self.report.be.el['vxoa_admin_auth']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
    
    def before(self):
        self.step.genStep('Click on button "%s" to change to report "%s".' % (self.report.el['button def_radius_tacacs'], self.report.el['text title']))
        self.report.be.button(ui_name=self.report.el['button def_radius_tacacs']).click()
        
    def test_RadiusTacacsReportEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.ta_tb = self.report.tb(table=self.report.vel['text def_tacacs_server_title'])

        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        
        self.step.genStep('Click "Add" button to add a radius server.')
        btn_add_radius = self.report.be.button(ui_name=self.report.vel['button def_radius_server_add'])
        btn_add_radius.click()
        self.report.vtb.set(value = {self.report.vel['table radius_server_key']:genRandomChar(length=10)})
        
        timeout = self.report.vel['table radius_server_timeout']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % timeout)
        neg_less = int(self.drive_data['timeout_range'][0]) - 1
        neg_bigger = int(self.drive_data['timeout_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        neg_vals = {}
        err_msg = self.report.vel['text invalid_timeout']
        neg_vals.update({timeout:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['radius_server_def'][3]]}})
        
        svr_ip = self.report.vel['table radius_server_ip']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % svr_ip)
        err_msg1 = self.report.vel['text invalid_server_ip']
        err_msg2 = self.report.vel['text invalid_multicast_ip']
        err_msg3 = self.report.vel['text invalid_loopback_ip']
        neg_vals.update({svr_ip:{err_msg1:self.drive_data['invalid_server_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg2:self.drive_data['multicast_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg3:self.drive_data['loopback_ip'] + [(lab_credentials.get('ip_1095'))]}})
        
        retries = self.report.vel['table radius_server_retries']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % retries)
        neg_less = int(self.drive_data['retry_range'][0]) - 1
        neg_bigger = int(self.drive_data['retry_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        err_msg = self.report.vel['text invalid_retry']
        neg_vals.update({retries:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['radius_server_def'][4]]}})
        
        port = self.report.vel['table radius_server_port']
        self.step.genStep('Generate invalid values for field "%s" of radius server.' % port)
        neg_less = int(self.drive_data['port_range'][0]) - 1
        neg_bigger = int(self.drive_data['port_range'][1]) + 1
        err_msg1 = self.report.vel['text invalid_port']
        err_msg2 = self.report.vel['text invalid_port_range']
        neg_vals.update({port:{err_msg1:[genRandomChar(length=1), '\ue007'] + [self.drive_data['radius_server_def'][1]], \
                                err_msg2:[neg_less, neg_bigger] + [self.drive_data['radius_server_def'][1]]}})
        
        for field, vals in list(neg_vals.items()):
            for msg, tds in list(vals.items()):
                good_val = tds.pop()
                for td in tds:
                    self.step.genStep('Use test data %s to set field %s in radius table.' % (td, field))
                    self.report.vtb.set(value = {field:td})
                    self.step.genStep('Verify the error message is displayed and right.')
                    assert_true(msg_bar.is_displayed())
                    assert_equal(msg_bar.text, msg)
                    self.step.genStep('Fill a correct value "%s" to the field %s.' % (good_val, field))
                    self.report.vtb.set(value = {field:good_val})
                    self.step.genStep('Verify the error message is disappeared.')
                    assert_false(msg_bar.is_displayed())
        
        timeout = self.report.vel['table tacacs_server_timeout']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % timeout)
        neg_less = int(self.drive_data['timeout_range'][0]) - 1
        neg_bigger = int(self.drive_data['timeout_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        neg_vals = {}
        err_msg = self.report.vel['text invalid_timeout']
        neg_vals.update({timeout:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['tacacs_server_def'][4]]}})
        
        svr_ip = self.report.vel['table tacacs_server_server']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % svr_ip)
        err_msg1 = self.report.vel['text invalid_server_ip']
        err_msg2 = self.report.vel['text invalid_multicast_ip']
        err_msg3 = self.report.vel['text invalid_loopback_ip']
        neg_vals.update({svr_ip:{err_msg1:self.drive_data['invalid_server_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg2:self.drive_data['multicast_ip'] + [(lab_credentials.get('ip_1095'))], \
                                err_msg3:self.drive_data['loopback_ip'] + [(lab_credentials.get('ip_1095'))]}})
        
        retries = self.report.vel['table tacacs_server_retries']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % retries)
        neg_less = int(self.drive_data['retry_range'][0]) - 1
        neg_bigger = int(self.drive_data['retry_range'][1]) + 1
        neg_chars = genRandomChar(length=1)
        err_msg = self.report.vel['text invalid_retry']
        neg_vals.update({retries:{err_msg:[neg_less, neg_bigger, neg_chars, self.drive_data['tacacs_server_def'][5]]}})
        
        port = self.report.vel['table tacacs_server_port']
        self.step.genStep('Generate invalid values for field "%s" of tacacs server.' % port)
        neg_less = int(self.drive_data['port_range'][0]) - 1
        neg_bigger = int(self.drive_data['port_range'][1]) + 1
        err_msg1 = self.report.vel['text tacacs_invalid_port']
        err_msg2 = self.report.vel['text invalid_port_range']
        neg_vals.update({port:{err_msg1:[genRandomChar(length=1), '\ue007'] + [self.drive_data['tacacs_server_def'][1]], \
                                err_msg2:[neg_less, neg_bigger] + [self.drive_data['tacacs_server_def'][1]]}})
        
        self.step.genStep('Click "Add" button to add a tacacs+ server.')
        btn_add_tacacs = self.report.be.button(ui_name=self.report.vel['button def_tacacs_server_add'], section=self.report.be.icon(attr=self.report.vel['section tacacs']).loc)
        btn_add_tacacs.click()
        self.report.ta_tb.set(value = {self.report.vel['table tacacs_server_key']:genRandomChar(length=10)})
        
        for field, vals in list(neg_vals.items()):
            for msg, tds in list(vals.items()):
                good_val = tds.pop()
                for td in tds:
                    self.step.genStep('Use test data %s to set field %s in tacacs table.' % (td, field))
                    self.report.ta_tb.set(value = {field:td})
                    self.step.genStep('Verify the error message is displayed and right.')
                    assert_true(msg_bar.is_displayed())
                    assert_equal(msg_bar.text, msg)
                    self.step.genStep('Fill a correct value "%s" to the field %s.' % (good_val, field))
                    self.report.ta_tb.set(value = {field:good_val})
                    self.step.genStep('Verify the error message is disappeared.')
                    assert_false(msg_bar.is_displayed())
        order_info = self.report.be.icon(attr=self.report.vel['section auth_content']).xpath
        order_first_sel = self.report.be.select(ui_name=self.report.vel['select def_auth_order_first'], axes='following-sibling', section=order_info)
        order_sec_sel = self.report.be.select(ui_name=self.report.vel['select def_auth_order_second'], axes='following-sibling', section=order_info)
        order_third_sel = self.report.be.select(ui_name=self.report.vel['select def_auth_order_third'], axes='following-sibling', section=order_info)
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
                    assert_true(msg_bar.is_displayed())
                    assert_equal(msg_bar.text, self.report.vel['text invalid_order'])
                    self.step.genStep('Set an authentication method to local to clear the error.')
                    order_third_sel.set(local_opt)
                    time.sleep(2)
                    assert_false(msg_bar.is_displayed())
        
        self.step.genStep('Add another radius server and change the ip and port to the same one as previous server.')
        btn_add_radius.click()
        self.report.vtb.set(value={self.report.vel['table radius_server_ip']:(lab_credentials.get('ip_1095')), self.report.vel['table radius_server_key']:genRandomChar(length=10)})
        
        self.step.genStep('Verify a correct error message is popped out.')
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text reduplicate_ip1_port'])
        self.report.vtb.delete()
        
        self.step.genStep('Add another tacacs server and change the ip and port to the same one as previous server')
        btn_add_tacacs.click()
        self.report.ta_tb.set(value={svr_ip:(lab_credentials.get('ip_1095')), self.report.vel['table tacacs_server_key']:genRandomChar(length=10)})
        
        self.step.genStep('Verify a correct error message is popped out.')
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.vel['text tacacs_reduplicate_ip1_port'])
    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
