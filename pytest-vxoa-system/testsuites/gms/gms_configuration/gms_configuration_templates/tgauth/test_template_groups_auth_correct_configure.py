import pytest
from api.common.gms_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgauth,
    pytest.mark.TestTGAuthConfig,
    pytest.mark.sanity_test
]
class TestTGAuthConfig(unittest.TestCase):
    """
    Verify the function of authentication template can works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.step.genStep('Open "Templates" tab.')
    
    def test_TGAuthConfig(self):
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
        tg.switchTemplate(tgels['link tn_auth_radius_tacacs'])
        
        self.step.genStep('Click "Add" button to add a radius server.')
        btn_apply_tmp = tg.be.button(ui_name=tgels['button apply_templates'])
        btn_cancel = tg.be.button(ui_name=tgels['button cancel'])
        btn_add_radius = tg.be.button(ui_name=ens['button radius_server_add'])
        btn_add_radius.click(1)
        
        self.step.genStep('Verify the default setting of new radius server are right.')
        radius_def = list(self.drive_data['radius_server_def'])
        radius_def.append(eval(radius_def.pop()))
        assert_equal([['1']+radius_def], tg.tb.data(columns='', included=False))
        
        self.step.genStep('Change all the values of the server.')
        timeout_begin = int(self.drive_data['timeout_range'][0])
        timeout_end = int(self.drive_data['timeout_range'][1])
        retry_begin = int(self.drive_data['retry_range'][0])
        retry_end = int(self.drive_data['retry_range'][1])
        port_begin = int(self.drive_data['port_range'][0])
        port_end = int(self.drive_data['port_range'][1])
        svr_ip = genIpAddr()[0]
        svr_key = genRandomChar(length = 9).replace('<','')
        svr_port = random.randint(port_begin, port_end)
        svr_timeout = str(random.randint(timeout_begin, timeout_end))
        svr_retry = random.randint(retry_begin, retry_end)
        r_key_name = ens['text radius_server_table_header_key']
        t_key_name = ens['text tacacs_server_table_header_key']
        svr_ip_hdr = ens['text radius_server_table_header_server']
        tg.tb.set(value={r_key_name:svr_key})
        time.sleep(2)
        tg.tb.set(value={svr_ip_hdr:svr_ip})
        time.sleep(2)
        tg.tb.set(value=[None, None, svr_port, None, svr_timeout, svr_retry, False])
        radius_value1 = [svr_ip, svr_port, svr_key, svr_timeout, svr_retry, False]
        radius1_show = ['1', svr_ip, str(svr_port), svr_timeout, str(svr_retry), False]
        
        self.step.genStep('Click "Add" button to add a tacacs server.')
        btn_add_tacacs = tg.be.button(ui_name=ens['button tacacs_server_add'], section=tg.be.icon(attr=ens['section tacacs']).loc)
        btn_add_tacacs.click()
        
        self.step.genStep('Verify the default setting of new tacacs server are right.')
        tacacs_def = list(self.drive_data['tacacs_server_def'])
        tacacs_def.append(eval(tacacs_def.pop()))
        assert_equal([['1']+tacacs_def], tg.ta_tb.data(columns='', included=False))
        
        self.step.genStep('Change all the values of the server.')
        svr_ip = genIpAddr()[0]
        svr_key = genRandomChar(length = 9).replace('<','')
        svr_port = random.randint(port_begin, port_end)
        svr_timeout = str(random.randint(timeout_begin, timeout_end))
        svr_retry = random.randint(retry_begin, retry_end)
        auth_type = random.choice(['pap', 'ascii'])
        tg.ta_tb.set(value=[None, svr_ip, svr_port, auth_type, svr_key, svr_timeout, svr_retry, False])
        tacacs_value1 = [svr_ip, svr_port, auth_type, svr_key, svr_timeout, svr_retry, False]
        tacacs1_show = ['1', svr_ip, str(svr_port), auth_type, svr_timeout, str(svr_retry), False]
        
        self.step.genStep('Configure "Authentication Order" randomly.')
        orders = tg.setAuthOrderRandomly()
        
        self.step.genStep('Configure "Authorization Information" randomly.')
        map_order = random.choice(self.drive_data['auth_map_order'])
        def_user = random.choice(self.drive_data['auth_def_user'])
        map_order_sel = tg.be.select(ui_name=ens['select auth_info_map_order'], axes='following-sibling', section=tg.be.icon(attr=ens['section info']).loc)
        def_user_sel = tg.be.select(ui_name=ens['select auth_info_def_user'], axes='following-sibling', section=tg.be.icon(attr=ens['section info']).loc)
        map_order_sel.set(map_order)
        def_user_sel.set(def_user)
        
        self.step.genStep('Verify buttons "Save As", "Save", "Add" and "Cancel" are enabled.')
        btn_save_as = tg.be.button(ui_name=tgels['button saveas'])
        btn_save = tg.be.button(ui_name=tgels['button save'])
        btns = [btn_save, btn_save_as, btn_cancel, btn_add_radius, btn_add_tacacs]
        for btn in btns:
            assert_true(btn.is_enabled())
        
        self.step.genStep('Verify button "Apply Templates" is disabled.')
        assert_false(btn_apply_tmp.is_enabled())
        
        self.step.genStep('Save the changes.')
        btn_save.click()
        tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify buttons "Save as" and "Add" are enabled.')
        time.sleep(3)
        btn_add_radius = tg.be.button(ui_name=ens['button radius_server_add'])
        btn_add_tacacs = tg.be.button(ui_name=ens['button tacacs_server_add'], section=tg.be.icon(attr=ens['section tacacs']).loc)
        btns = [btn_save_as, btn_add_radius, btn_add_tacacs]
        for btn in btns:
            assert_true(btn.is_enabled())
        
        self.step.genStep('Verify button "Save", "Cancel" are disabled and "Apply Templates" is enabled.')
        assert_false(btn_save.is_enabled())
        assert_false(btn_cancel.is_enabled())
        assert_true(btn_apply_tmp.is_enabled())
        
        self.step.genStep('Add another server for radius and tacacs.')
        btn_add_radius.click()
        ip1 = genIpAddr()[0]
        ip2 = genIpAddr()[0]
        key1 = genRandomChar(length = 9).replace('<','')
        key2 = genRandomChar(length = 10).replace('<','')
        retry_num = '3'
        tg.tb.set(value={'Server IP':ip1, 'Key':key1, 'Retries':retry_num})
        btn_add_tacacs.click()
        tg.ta_tb.set(value={'Server IP':ip2, 'Key':key2, 'Retries':retry_num})
        btn_save.click()
        tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify all the servers are displayed in web page.')
        radius2_show = ['2', ip1, radius_def[1], radius_def[3], retry_num, True]
        tacacs2_show = ['2', ip2, tacacs_def[1], tacacs_def[2], tacacs_def[4], retry_num, True]
        time.sleep(3)
        assert_true(assertRecordsEqual([radius1_show, radius2_show], tg.tb.data(columns=['Key', ''], included=False)))
        assert_true(assertRecordsEqual([tacacs1_show, tacacs2_show], tg.ta_tb.data(columns=['Key', ''], included=False)))
        
        self.step.genStep('Clear the value of "Retries" in servers.')
        tg.tb.set(row=ip1, value=[None,None,None,None,None,'\ue017'])
        tg.ta_tb.set(row=ip2, value=[None,None,None,None,None,None,'\ue017'])
        
        self.step.genStep('Save it.')
        btn_save.click()
        tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify "Retries" is "0".')
        time.sleep(3)
        assert_true(['2', ip1, radius_def[1], radius_def[3], '0', True] in tg.tb.data(columns=[r_key_name, ''], included=False))
        assert_true(['2', ip2, tacacs_def[1], tacacs_def[2], tacacs_def[4], '0', True] in tg.ta_tb.data(columns=[t_key_name, ''], included=False))
        
        self.step.genStep('Change all the configuration of authentication randomly.')
        orders = tg.setAuthOrderRandomly()
        map_order = random.choice(self.drive_data['auth_map_order'])
        def_user = random.choice(self.drive_data['auth_def_user'])
        map_order_sel = tg.be.select(ui_name=ens['select auth_info_map_order'], axes='following-sibling', section=tg.be.icon(attr=ens['section info']).loc)
        def_user_sel = tg.be.select(ui_name=ens['select auth_info_def_user'], axes='following-sibling', section=tg.be.icon(attr=ens['section info']).loc)
        map_order_sel.set(map_order)
        def_user_sel.set(def_user)
        radius_value2 = ['2', genIpAddr()[0], str(random.randint(port_begin, port_end)), genRandomChar(length = 9).replace('<',''), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), True]
        radius_value3 = ['1', genIpAddr()[0], str(random.randint(port_begin, port_end)), genRandomChar(length = 9).replace('<',''), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), False]
        tacacs_value2 = ['2', genIpAddr()[0], str(random.randint(port_begin, port_end)), random.choice(['pap', 'ascii']), genRandomChar(length = 9).replace('<',''), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), True]
        tacacs_value3 = ['1', genIpAddr()[0], str(random.randint(port_begin, port_end)), random.choice(['pap', 'ascii']), genRandomChar(length = 9).replace('<',''), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), False]
        tg.tb.select(row=ip1)
        rv2 = radius_value2[:]
        tg.tb.set(value=rv2)
        tg.tb.select(row=radius_value1[0])
        rv3 = radius_value3[:]
        tg.tb.set(value=rv3)
        tg.ta_tb.select(row=ip2)
        tv2 = tacacs_value2[:]
        tg.ta_tb.set(value=tv2)
        tg.ta_tb.select(row=tacacs_value1[0])
        tv3 = tacacs_value3[:]
        tg.ta_tb.set(value=tv3)
        
        self.step.genStep('Save it.')
        btn_save.click()
        tg.waitWaitingDialogInvisiable()
        time.sleep(3)
        
        self.step.genStep('Verify all the configuration are changed successfully in web page.')
        sect_order = tg.be.icon(attr=ens['section order']).loc
        sect_info = tg.be.icon(attr=ens['section info']).loc
        first_sel = tg.be.select(ui_name=ens['select auth_order_first'], axes='following-sibling', section=sect_order)
        sec_sel = tg.be.select(ui_name=ens['select auth_order_second'], axes='following-sibling', section=sect_order)
        third_sel = tg.be.select(ui_name=ens['select auth_order_third'], axes='following-sibling', section=sect_order)
        map_order_sel = tg.be.select(ui_name=ens['select auth_info_map_order'], axes='following-sibling', section=sect_info)
        def_user_sel = tg.be.select(ui_name=ens['select auth_info_def_user'], axes='following-sibling', section=sect_info)
        assert_equal(orders, [first_sel.value, sec_sel.value, third_sel.value])
        assert_equal([map_order, def_user], [map_order_sel.value, def_user_sel.value])
        r_key2 = radius_value2.pop(3)
        r_key3 = radius_value3.pop(3)
        assert_true(assertRecordsEqual([radius_value2, radius_value3], tg.tb.data(columns=['Key', ''], included=False)))
        t_key2 = tacacs_value2.pop(4)
        t_key3 = tacacs_value3.pop(4)
        assert_true(assertRecordsEqual([tacacs_value2, tacacs_value3], tg.ta_tb.data(columns=['Key', ''], included=False)))
        
        self.step.genStep('Change all the configuration randomly and not save.')
        tg.setAuthOrderRandomly()
        map_order_sel.set(random.choice(self.drive_data['auth_map_order']))
        def_user_sel.set(random.choice(self.drive_data['auth_def_user']))
        tg.tb.select(row=radius_value3[1])
        tg.tb.set(value=[None, genIpAddr()[0], str(random.randint(port_begin, port_end)), genRandomChar(length = 9).replace('<',''), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), True])
        tg.tb.select(row=radius_value2[1])
        tg.tb.set(value=[None, genIpAddr()[0], str(random.randint(port_begin, port_end)), genRandomChar(length = 9).replace('<',''), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), False])
        tg.ta_tb.select(row=tacacs_value3[1])
        tg.ta_tb.set(value=[None, genIpAddr()[0], str(random.randint(port_begin, port_end)), random.choice(['pap', 'ascii']), genRandomChar(length = 9).replace('<',''), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), True])
        tg.ta_tb.select(row=tacacs_value2[1])
        tg.ta_tb.set(value=[None, genIpAddr()[0], str(random.randint(port_begin, port_end)), random.choice(['pap', 'ascii']), genRandomChar(length = 9).replace('<',''), \
                        str(random.randint(timeout_begin, timeout_end)), str(random.randint(retry_begin, retry_end)), False])
        
        self.step.genStep('Verify button "Cancel" is enabled')
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Click "Cancel" and verify all the configuration are restored.')
        btn_cancel.click(6)
        sect_order = tg.be.icon(attr=ens['section order']).loc
        sect_info = tg.be.icon(attr=ens['section info']).loc
        first_sel = tg.be.select(ui_name=ens['select auth_order_first'], axes='following-sibling', section=sect_order)
        sec_sel = tg.be.select(ui_name=ens['select auth_order_second'], axes='following-sibling', section=sect_order)
        third_sel = tg.be.select(ui_name=ens['select auth_order_third'], axes='following-sibling', section=sect_order)
        map_order_sel = tg.be.select(ui_name=ens['select auth_info_map_order'], axes='following-sibling', section=sect_info)
        def_user_sel = tg.be.select(ui_name=ens['select auth_info_def_user'], axes='following-sibling', section=sect_info)
        assert_equal(orders, [first_sel.value, sec_sel.value, third_sel.value])
        assert_equal([map_order, def_user], [map_order_sel.value, def_user_sel.value])
        assert_true(assertRecordsEqual([radius_value2, radius_value3], tg.tb.data(columns=['Key', ''], included=False)))
        assert_true(assertRecordsEqual([tacacs_value2, tacacs_value3], tg.ta_tb.data(columns=['Key', ''], included=False)))
        
        self.step.genStep('Verify button "Cancel" is disabled.')
        assert_false(btn_cancel.is_enabled())
        
        self.step.genStep('Click "Add" to add the third server to tables of radius and tacacs.')
        btn_add_radius = tg.be.button(ui_name=ens['button radius_server_add'])
        btn_add_tacacs = tg.be.button(ui_name=ens['button tacacs_server_add'], section=tg.be.icon(attr=ens['section tacacs']).loc)
        btn_add_radius.click()
        normal_ip = genIpAddr()[0]
        
        tg.tb.set(value={'Server IP':normal_ip, r_key_name:r_key3})
        btn_add_tacacs.click()
        tg.ta_tb.set(value={'Server IP':normal_ip, t_key_name:t_key3})
        
        self.step.genStep('Verify a new server is populated in the both two tables.')
        assert_equal(3, len(tg.tb.data()))
        assert_equal(3, len(tg.ta_tb.data()))
        
        self.step.genStep('Verify the two "Add" buttons are all disabled.')
        assert_false(btn_add_radius.is_enabled())
        assert_false(btn_add_tacacs.is_enabled())
        
        self.step.genStep('Verify button "Cancel" is enabled')
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Click button "Cancel" and verify only two servers are in each table.')
        btn_cancel.click(3)
        assert_equal(2, len(tg.tb.data()))
        assert_equal(2, len(tg.ta_tb.data()))
        
        self.step.genStep('Select the other appliance in the tree menu.')
        other_app = ApMgmGlobals.getOtherAppliance()
        test_app = other_app['mgmt_addr'] + ' ' + '(' + other_app['name'].upper() + ')'
        DynaTree().select(test_app)
        
        self.step.genStep("Enable the template and apply the template to the appliance.")
        apply_msg = tg.applyTemp([tgels['link tn_auth_radius_tacacs']])[other_app['name'].upper()][tgels['link tn_auth_radius_tacacs']]
        
        self.step.genStep('Verify apply is successful.')
        assert_equal(ens['text apply_success'], apply_msg)
        
        self.step.genStep('Get all the authentication configuration of other appliance through rest URL.')
        app_order = tg.getAuthOrderByRest(other_app='yes')
        app_info = tg.getAuthInfoByRest(other_app='yes')
        app_radius = tg.getAuthServerCfgListByRest(other_app='yes')
        app_tacacs = tg.getAuthServerCfgListByRest(svr_type='tacacs', other_app='yes')
        
        self.step.genStep('Verify the configuration are right.')
        assert_equal(app_order, orders)
        assert_equal(app_info, [map_order, def_user])
        for svr in app_radius:
            svr.insert(1, str(svr.pop(1)))
            svr.insert(4, str(svr.pop(4)))
            svr.pop(3)
        expect_radius_data = [radius_value2, radius_value3]
        assert_true(assertRecordsEqual(expect_radius_data, app_radius))
        for svr in app_tacacs:
            svr.insert(1, str(svr.pop(1)))
            svr.insert(5, str(svr.pop(5)))
            svr.pop(4)
        expect_tacacs_data = [tacacs_value2, tacacs_value3]
        assert_true(assertRecordsEqual(expect_tacacs_data, app_tacacs))
        
        self.step.genStep('Click all "X" icons.')
        tg.ta_tb.delete()
        tg.tb.delete()
        
        self.step.genStep('Verify all servers disappear from the tables.')
        assert_equal(0, len(tg.tb.data()))
        assert_equal(0, len(tg.ta_tb.data()))
        
        self.step.genStep('Save and verify all the servers are really deleted from the web page.')
        btn_save.click()
        tg.waitWaitingDialogInvisiable()
        time.sleep(3)
        assert_equal(0, len(tg.tb.data()))
        assert_equal(0, len(tg.ta_tb.data()))
        
    def tearDown(self):
        try:
            self.step.genStep('Appy default template of authentication to restore appliance.')
            self.tg.switchTempGroup(self.tgels['default_temp_group'])
            self.tg.applyTemp([self.tgels['link tn_auth_radius_tacacs']])
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
