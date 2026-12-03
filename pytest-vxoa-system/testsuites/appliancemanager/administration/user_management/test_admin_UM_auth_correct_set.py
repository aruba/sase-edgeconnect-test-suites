import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.UM,
    pytest.mark.auth,
    pytest.mark.TestAdminAuthCorrectSet
]
class TestAdminAuthCorrectSet(unittest.TestCase):
    """
    Verify web UI of authentication can be set correctly.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_AdminAuthCorrectSet(self):
        self.step.genStep('Click "Add" button to add a radius server.')
        self.aua = AdminUMAuth()
        self.aua.tb.delete()
        self.aua.ta_tb.delete()
        self.btn_apply = self.aua.be.button(ui_name=self.aua.ens['button apply'])
        self.btn_apply.click()
        self.aua.waitWaitingDialogInvisiable()
        btn_cancel = self.aua.be.button(ui_name=self.aua.ens['button cancel'])
        btn_add_radius = self.aua.be.button(ui_name=self.aua.ens['button def_radius_server_add'])
        btn_add_radius.click()
        
        self.step.genStep('Verify the default setting of new radius server are right.')
        radius_def = self.drive_data['radius_server_def']
        radius_def.append(eval(radius_def.pop()))
        assert_equal([radius_def], self.aua.tb.data(columns=[self.aua.ens['table rs_order'], ''], included=False))
        
        self.step.genStep('Change all the values of the server.')
        timeout_begin = int(self.drive_data['timeout_range'][0])
        timeout_end = int(self.drive_data['timeout_range'][1])
        retry_begin = int(self.drive_data['retry_range'][0])
        retry_end = int(self.drive_data['retry_range'][1])
        port_begin = int(self.drive_data['port_range'][0])
        port_end = int(self.drive_data['port_range'][1])
        svr_ip = genIpAddr()[0]
        svr_key = genRandomChar(length = 8)
        svr_port = random.randint(port_begin, port_end)
        svr_timeout = random.randint(timeout_begin, timeout_end)
        svr_retry = random.randint(retry_begin, retry_end)
        self.aua.tb.set(value=[None, svr_ip, svr_port, svr_key, svr_timeout, svr_retry, False])
        radius_value1 = [svr_ip, svr_port, svr_timeout, svr_retry, False]
        
        self.step.genStep('Click "Add" button to add a tacacs server.')
        btn_add_tacacs = self.aua.be.button(ui_name=self.aua.ens['button def_tacacs_server_add'], section=self.aua.be.icon(attr=self.aua.ens['section tacacs']).loc)
        btn_add_tacacs.click()
        
        self.step.genStep('Verify the default setting of new tacacs server are right.')
        tacacs_def = self.drive_data['tacacs_server_def']
        tacacs_def.append(eval(tacacs_def.pop()))
        assert_equal([tacacs_def], self.aua.ta_tb.data(columns=[self.aua.ens['table ts_order'], ''], included=False))
        
        self.step.genStep('Change all the values of the server.')
        svr_ip = genIpAddr()[0]
        svr_key = genRandomChar(length = 8)
        svr_port = random.randint(port_begin, port_end)
        svr_timeout = random.randint(timeout_begin, timeout_end)
        svr_retry = random.randint(retry_begin, retry_end)
        auth_type = random.choice(['pap', 'ascii'])
        self.aua.ta_tb.set(value=[None, svr_ip, svr_port, auth_type, svr_key, svr_timeout, svr_retry, False])
        tacacs_value1 = [svr_ip, svr_port, auth_type, svr_timeout, svr_retry, False]
        
        self.step.genStep('Configure "Authentication Order" randomly.')
        orders = self.aua.setAuthOrderRandomly()
        
        self.step.genStep('Configure "Authorization Information" randomly.')
        map_order = random.choice(self.drive_data['auth_map_order'])
        def_user = random.choice(self.drive_data['auth_def_user'])
        self.sel_xpath = sel_xpath = self.aua.be.icon(attr=self.aua.ens['section auth_content']).xpath
        map_order_sel = self.aua.be.select(ui_name=self.aua.ens['select def_auth_info_map_order'], axes='following-sibling', section=sel_xpath)
        def_user_sel = self.aua.be.select(ui_name=self.aua.ens['select def_auth_info_def_user'], axes='following-sibling', section=sel_xpath)
        map_order_sel.set(map_order)
        def_user_sel.set(def_user)
        
        self.step.genStep('Verify buttons "Apply" and "Cancel" are enabled.')
        assert_true(self.btn_apply.is_enabled() and btn_cancel.is_enabled())
        
        self.step.genStep('Apply the changes.')
        self.btn_apply.click()
        
        self.step.genStep('Verify message of applying successfully is shown.')
        self.aua.waitWaitingDialogInvisiable()
        assert_true(self.aua.be.text(ui_name=self.aua.ens['text apply_success']).is_displayed())
        
        self.step.genStep('Verify buttons "Apply" and "Cancel" are disabled.')
        assert_false(self.btn_apply.is_enabled() or btn_cancel.is_enabled())
 
        self.step.genStep('Verify the changes is saved to running configuration.')
        assert_equal(orders, self.aua.getAuthOrderByRest())
        assert_equal([map_order, def_user], self.aua.getAuthInfoByRest())
        rl = self.aua.getServerCfgListByRest()[0]
        rl.pop(2)
        assert_equal(radius_value1, rl)
        tl = self.aua.getServerCfgListByRest(svr_type='tacacs')[0]
        tl.pop(3)
        assert_equal(tacacs_value1, tl)
        
        self.step.genStep('Add another server for radius and tacacs.')
        btn_add_radius.click()
        ip1 = genIpAddr()[0]
        ip2 = genIpAddr()[0]
        key1 = genRandomChar(length = 9)
        key2 = genRandomChar(length = 10)
        retry_num = '3'
        self.aua.tb.set(value={'Server IP':ip1, 'Key':key1, 'Retries':retry_num})
        btn_add_tacacs.click()
        self.aua.ta_tb.set(value={'Server IP':ip2, 'Key':key2, 'Retries':retry_num})
        self.btn_apply.click()
        
        self.step.genStep('Verify message of applying successfully is shown.')
        self.aua.waitWaitingDialogInvisiable()
        assert_true(self.aua.be.text(ui_name=self.aua.ens['text apply_success']).is_displayed())
        
        self.step.genStep('Verify the new servers are displayed in web page.')
        assert_true([ip1, radius_def[1], radius_def[3], retry_num, True] in self.aua.tb.data(columns=['Key', '', self.aua.ens['table rs_order']], included=False))
        assert_true([ip2, tacacs_def[1], tacacs_def[2], tacacs_def[4], retry_num, True] in self.aua.ta_tb.data(columns=['Key', '', self.aua.ens['table ts_order']], included=False))
        
        self.step.genStep('Clear the value of "Retries" in servers.')
        self.aua.tb.set(value=[None,None,None,None,None,'\ue017'])
        self.aua.ta_tb.set(value=[None,None,None,None,None,None,'\ue017'])
        
        self.step.genStep('Apply and verify message of applying successfully is shown.')
        self.btn_apply.click()
        self.aua.waitWaitingDialogInvisiable()
        assert_true(self.aua.be.text(ui_name=self.aua.ens['text apply_success']).is_displayed())
        
        self.step.genStep('Verify the "Keys" are empty and "Retries" are "0".')
        r_key_name = self.aua.ens['table radius_server_key']
        t_key_name = self.aua.ens['table tacacs_server_key']
        assert_true([ip1, radius_def[1], radius_def[3], '0', True] in self.aua.tb.data(columns=[r_key_name, '', self.aua.ens['table rs_order']], included=False))
        assert_true([ip2, tacacs_def[1], tacacs_def[2], tacacs_def[4], '0', True] in self.aua.ta_tb.data(columns=[r_key_name, '', self.aua.ens['table ts_order']], included=False))
        
        self.step.genStep('Change all the configuration of authentication randomly.')
        orders = self.aua.setAuthOrderRandomly()
        map_order = random.choice(self.drive_data['auth_map_order'])
        def_user = random.choice(self.drive_data['auth_def_user'])
        map_order_sel.set(map_order)
        def_user_sel.set(def_user)
        radius_value2 = [None, genIpAddr()[0], str(random.randint(port_begin, port_end)), genRandomChar(length = 8), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), True]
        radius_value3 = [None, genIpAddr()[0], str(random.randint(port_begin, port_end)), genRandomChar(length = 8), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), False]
        tacacs_value2 = [None, genIpAddr()[0], str(random.randint(port_begin, port_end)), random.choice(['pap', 'ascii']), genRandomChar(length = 8), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), True]
        tacacs_value3 = [None, genIpAddr()[0], str(random.randint(port_begin, port_end)), random.choice(['pap', 'ascii']), genRandomChar(length = 8), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), False]
        self.aua.tb.set(value=radius_value2)
        self.aua.tb.select(row=radius_value1[0])
        self.aua.tb.set(value=radius_value3)
        self.aua.ta_tb.select(row=ip2)
        self.aua.ta_tb.set(value=tacacs_value2)
        self.aua.ta_tb.select(row=tacacs_value1[0])
        self.aua.ta_tb.set(value=tacacs_value3)
        
        self.step.genStep('Apply and verify message of applying successfully is shown.')
        self.btn_apply.click()
        self.aua.waitWaitingDialogInvisiable()
        assert_true(self.aua.be.text(ui_name=self.aua.ens['text apply_success']).is_displayed())
        
        self.step.genStep('Verfiy all the configuration is changed successfully in web page.')
        first_sel = self.aua.be.select(ui_name=self.aua.ens['select def_auth_order_first'], axes='following-sibling', section=sel_xpath)
        sec_sel = self.aua.be.select(ui_name=self.aua.ens['select def_auth_order_second'], axes='following-sibling', section=sel_xpath)
        third_sel = self.aua.be.select(ui_name=self.aua.ens['select def_auth_order_third'], axes='following-sibling', section=sel_xpath)
        assert_equal(orders, [first_sel.value, sec_sel.value, third_sel.value])
        assert_equal([map_order, def_user], [map_order_sel.value, def_user_sel.value])
        radius_value2.pop(0)
        radius_value2.pop(2)
        radius_value3.pop(0)
        radius_value3.pop(2)
        assert_true(assertRecordsEqual([radius_value2, radius_value3], self.aua.tb.data(columns=['Key', '', self.aua.ens['table rs_order']], included=False)))
        tacacs_value2.pop(0)
        tacacs_value2.pop(3)
        tacacs_value3.pop(0)
        tacacs_value3.pop(3)
        assert_true(assertRecordsEqual([tacacs_value2, tacacs_value3], self.aua.ta_tb.data(columns=['Key', '', self.aua.ens['table ts_order']], included=False)))
        
        self.step.genStep('Change all the configuration randomly and not apply.')
        self.aua.setAuthOrderRandomly()
        map_order_sel.set(random.choice(self.drive_data['auth_map_order']))
        def_user_sel.set(random.choice(self.drive_data['auth_def_user']))
        self.aua.tb.select(row=radius_value3[0])
        self.aua.tb.set(value=[None, genIpAddr()[0], str(random.randint(port_begin, port_end)), genRandomChar(length = 8), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), True])
        self.aua.tb.select(row=radius_value2[0])
        self.aua.tb.set(value=[None, genIpAddr()[0], str(random.randint(port_begin, port_end)), genRandomChar(length = 8), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), False])
        self.aua.ta_tb.select(row=tacacs_value3[0])
        self.aua.ta_tb.set(value=[None, genIpAddr()[0], str(random.randint(port_begin, port_end)), random.choice(['pap', 'ascii']), genRandomChar(length = 8), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), True])
        self.aua.ta_tb.select(row=tacacs_value2[0])
        self.aua.ta_tb.set(value=[None, genIpAddr()[0], str(random.randint(port_begin, port_end)), random.choice(['pap', 'ascii']), genRandomChar(length = 8), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), False])
        
        self.step.genStep('Verify button "Cancel" is enabled')
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Click "Cancel" and verify all the configuration are restored.')
        btn_cancel.click()
        assert_equal(orders, [first_sel.value, sec_sel.value, third_sel.value])
        assert_equal([map_order, def_user], [map_order_sel.value, def_user_sel.value])
        assert_true(assertRecordsEqual([radius_value2, radius_value3], self.aua.tb.data(columns=['Key', '', self.aua.ens['table rs_order']], included=False)))
        assert_true(assertRecordsEqual([tacacs_value2, tacacs_value3], self.aua.ta_tb.data(columns=['Key', '', self.aua.ens['table ts_order']], included=False)))
        
        self.step.genStep('Verify button "Cancel" is disabled.')
        assert_false(btn_cancel.is_enabled())
        
        self.step.genStep('Click "Add" to add the third server to tables of radius and tacacs.')
        btn_add_radius.click()
        gnl_key = genRandomChar(length=12)
        self.aua.tb.set(value={'Server IP':genIpAddr()[0], r_key_name:gnl_key})
        btn_add_tacacs.click()
        self.aua.ta_tb.set(value={'Server IP':genIpAddr()[0], t_key_name:gnl_key})
        
        self.step.genStep('Verify a new server is populated in the both two tables.')
        assert_equal(3, len(self.aua.tb.data()))
        assert_equal(3, len(self.aua.ta_tb.data()))
        
        self.step.genStep('Verify the two "Add" buttons are all disabled.')
        assert_false(btn_add_radius.is_enabled())
        assert_false(btn_add_tacacs.is_enabled())
        
        self.step.genStep('Verify button "Cancel" is enabled')
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Click button "Cancel" and verify only two servers are in each table.')
        btn_cancel.click()
        assert_equal(2, len(self.aua.tb.data()))
        assert_equal(2, len(self.aua.ta_tb.data()))
              
        self.step.genStep('Click all "X" icons.')
        self.aua.ta_tb.delete()
        self.aua.tb.delete()
        
        self.step.genStep('Verify all servers disappear from the tables.')
        assert_equal(0, len(self.aua.tb.data()))
        assert_equal(0, len(self.aua.ta_tb.data()))
        
        self.step.genStep('Apply and verify message of applying successfully is shown.')
        self.btn_apply.click()
        self.aua.waitWaitingDialogInvisiable()
        assert_true(self.aua.be.text(ui_name=self.aua.ens['text apply_success']).is_displayed())
        
        self.step.genStep('Verify all the servers are really deleted from the web page.')
        assert_equal(0, len(self.aua.tb.data()))
        assert_equal(0, len(self.aua.ta_tb.data()))
        
    def tearDown(self):
        try:
            self.step.genStep('Restore the configuration of authentication.')
            self.aua.tb.delete()
            self.aua.ta_tb.delete()
            self.aua.be.select(ui_name=self.aua.ens['select def_auth_order_first'], axes='following-sibling', section=self.sel_xpath).set(self.drive_data['auth_order_first'][0])
            self.aua.be.select(ui_name=self.aua.ens['select def_auth_order_second'], axes='following-sibling', section=self.sel_xpath).set(self.drive_data['auth_order_second'][0])
            self.aua.be.select(ui_name=self.aua.ens['select def_auth_order_third'], axes='following-sibling', section=self.sel_xpath).set(self.drive_data['auth_order_third'][0])
            self.aua.be.select(ui_name=self.aua.ens['select def_auth_info_map_order'], axes='following-sibling', section=self.sel_xpath).set(self.drive_data['auth_map_order'][1])
            self.aua.be.select(ui_name=self.aua.ens['select def_auth_info_def_user'], axes='following-sibling', section=self.sel_xpath).set(self.drive_data['auth_def_user'][0])
            self.btn_apply.click()
            self.aua.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
