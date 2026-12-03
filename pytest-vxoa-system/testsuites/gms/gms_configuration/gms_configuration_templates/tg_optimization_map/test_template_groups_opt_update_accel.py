import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_optimization_map,
    pytest.mark.test_TemplateGroupsOptUpdateAccel
]
class TestTemplateGroupsOptUpdateAccel(unittest.TestCase):
    """
    Verify tcp acceleration details can be updated and applied successfully.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.gms_win = Sel().getCurrentWindow()
        self.ap_win = Sel().openNewWindow()
        Sel().switchWindow(self.ap_win)
        assert_true(LoginAp(ApMgmGlobals.getOtherAppliance()).login())
        self.opt = OptimizationAp()
        Sel().switchWindow(self.gms_win)
        self.tg = TemplateGroupsGms()
        menu = MenuGms()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        tabnav = TabNavGms()
        tabnav.switch(self.tg.menu_nav[1])
        self.tg_el = self.tg.be.el["gms_templates"]
        self.el = self.tg.be.el["gms_templates_opt_policies"]
        self.tg.tb(index=self.el['table priority'])
        
    def __clickAccelDetail(self, rule_pri):
        rule_pri =  str(rule_pri)
        loc1 = self.tg.tb.select(row=rule_pri)['loc']
        self.tg.be.icon(attr=self.el['icon accel_detail'], section=loc1).click(6)
        mss = self.tg.be.checkbox(ui_name=self.el['checkbox adjust_mss'], axes='following')
        ppb = self.tg.be.checkbox(ui_name=self.el['checkbox ppb'], axes='following')
        syn_opt = self.tg.be.checkbox(ui_name=self.el['checkbox tcp_syn_opt'], axes='following')
        rp_or = self.tg.be.checkbox(ui_name=self.el['checkbox tcp_rp_override'], axes='following')
        at_rst = self.tg.be.checkbox(ui_name=self.el['checkbox tcp_auto_reset'], axes='following')
        ibl = self.tg.be.checkbox(ui_name=self.el['checkbox tcp_ibl'], axes='following')
        e2e = self.tg.be.checkbox(ui_name=self.el['checkbox e2efin'], axes='following')
        wws = self.tg.be.inputbox(ui_name=self.el['inputbox wws'], axes='following')
        sld = self.tg.be.inputbox(ui_name=self.el['inputbox sld'], axes='following')
        wcc = self.tg.be.select(ui_name=self.el['select wcc'], axes='following')
        l2wb = self.tg.be.inputbox(ui_name=self.el['inputbox l2wbuffer'], axes='following', ui_name_partial=True)
        w2lb = self.tg.be.inputbox(ui_name=self.el['inputbox w2lbuffer'], axes='following', ui_name_partial=True)
        slowlan = self.tg.be.inputbox(ui_name=self.el['inputbox slowlan_winpenalty'], axes='following')
        wsfclamp = self.tg.be.inputbox(ui_name=self.el['inputbox lanside_wsfclamp'], axes='following')
        persistdrop = self.tg.be.inputbox(ui_name=self.el['inputbox tcp_persistdrop'], axes='following')
        keepintvl = self.tg.be.inputbox(ui_name=self.el['inputbox tcp_keepintvl'], axes='following', ui_name_partial=True)
        keepcnt = self.tg.be.inputbox(ui_name=self.el['inputbox tcp_keepcnt'], axes='following', ui_name_partial=True)
        keepidle = self.tg.be.inputbox(ui_name=self.el['inputbox tcp_keepidle'], axes='following', ui_name_partial=True) 
        return [mss, ppb, syn_opt, rp_or, at_rst, ibl, e2e, wws, sld, wcc, l2wb, w2lb, slowlan, wsfclamp, persistdrop, keepintvl, keepcnt, keepidle]
    
    def __verifyBtnsStatus(self, btn_status_list):
        for btn_sts in btn_status_list:
            assert_equal(btn_sts[0].is_enabled(), btn_sts[1])
        
    def test_TemplateGroupsOptUpdateAccel(self):
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        temp = self.tg_el["link tn_opt_policies"]
        self.step.genStep('Switch to "%s" template.' % temp)
        self.tg.switchTemplate(temp)
        
        self.step.genStep("Add two new rules.")
        prio1 = random.randint(1000, 9999)
        prio2 = prio1 + 10
        btn_add_rule = self.tg.be.button(ui_name=self.el['button add_rule'])
        btn_add_rule.click(1)
        self.tg.tb.set(value={self.el['table priority']:prio1})
        btn_add_rule.click(1)
        #self.tg.tb.set(row=str(1000), value={self.el['table priority']:prio2})
        
        self.step.genStep("Save the two rules.")
        btn_save = self.tg.be.button(ui_name=self.tg_el['button save'])
        btn_save.click()
        self.tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('Click the icon of "tcp accel details" of the first rule.')
        loc1 = self.tg.tb.select(row=str(prio1))['loc']
        self.tg.be.icon(attr=self.el['icon accel_detail'], section=loc1).click(6)
        
        self.step.genStep('Verify the dialog for configuring tcp acceleration is popped out.')
        accel_dg = self.tg.be.icon(attr=self.el['icon accel_dialog'])
        assert_true(accel_dg.is_displayed())
        
        self.step.genStep('Click icon "X" and verify the dialog disappears.')
        self.close_icon = self.tg.be.button(ui_name=self.tg.be.el['common_element']['button close_dialog'], section=self.el['text accel_detail_title'])
        self.close_icon.click()
        assert_false(accel_dg.is_displayed())
        
        self.step.genStep('Click the icon of "tcp accel details" of the first rule again.')
        acl_els = self.__clickAccelDetail(prio1)
        accel_dg = self.tg.be.icon(attr=self.el['icon accel_dialog'])
        
        self.step.genStep('Change the dialog setting randomly and press Ok.')
        org_val = [True, True, True, True, False, False, True, '8', '9', 'optimized', '64000', '64000', '0', '0', '0', '30', '8', '600']
        new_val = [False, False, False, False, True, True, False, str(random.choice(self.drive_data['accel_wws_range'])), str(random.choice(self.drive_data['accel_sld_range'])), \
                    str(random.choice(['standard', 'aggressive'])), str(random.choice(self.drive_data['accel_l2wb_range'])), str(random.choice(self.drive_data['accel_w2lb_range'])), \
                    str(random.choice(self.drive_data['accel_slowlan_range'])), str(random.choice(self.drive_data['accel_wsfclamp_range'])), str(random.choice(self.drive_data['accel_persistdrop_range'])), \
                    str(random.choice(self.drive_data['accel_keepintvl_range'])), str(random.choice(self.drive_data['accel_keepcnt_range'])), str(random.choice(self.drive_data['accel_keepidle_range']))]
        
        for i in range(0, 18):
            acl_els[i].set(new_val[i])
            time.sleep(0.5)
        btn_ok = self.tg.be.icon(attr=self.el['icon acl_ok'])
        btn_ok.click()

        self.step.genStep('Verify the dialog is closed.')
        assert_false(accel_dg.is_displayed())
        
        self.step.genStep('Verify the status of buttons are right.')
        btn_save = self.tg.be.button(ui_name=self.tg_el['button save'])
        btn_saveas = self.tg.be.button(ui_name=self.tg_el['button saveas'])
        btn_cancel = self.tg.be.button(ui_name=self.tg_el['button cancel'])
        btn_apply_tmp = self.tg.be.button(ui_name=self.tg_el['button apply_templates'])
        self.__verifyBtnsStatus([[btn_save, True], [btn_saveas, True], [btn_cancel, True], [btn_apply_tmp, False]])
        
        self.step.genStep('Click button Cancel.')
        btn_cancel.click()
        
        self.step.genStep('Verify the status of buttons are right.')
        self.__verifyBtnsStatus([[btn_save, False], [btn_saveas, True], [btn_cancel, False], [btn_apply_tmp, True]])
        
        self.step.genStep('Click the icon to open the accel dialog again.')
        acl_els = self.__clickAccelDetail(prio1)
        
        self.step.genStep('Verify the configuration is canceled.')
        for i in range(0, 18):
            assert_equal(org_val[i], acl_els[i].value)
        
        self.step.genStep('Change the dialog setting randomly and press Ok.')
        for i in range(0, 18):
            acl_els[i].set(new_val[i])
            time.sleep(0.5)
        btn_ok = self.tg.be.icon(attr=self.el['icon acl_ok'])
        btn_ok.click()
        
        self.step.genStep('Click save.')
        btn_save.click()
        self.tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify the status of buttons are right.')
        self.__verifyBtnsStatus([[btn_save, False], [btn_saveas, True], [btn_cancel, False], [btn_apply_tmp, True]])
        
        self.step.genStep('Click the icon of "tcp accel details" of the second rule and verify the configuration is not updated.')
        Sel().refresh()
        acl_els = self.__clickAccelDetail(prio2)
        for i in range(0, 18):
            assert_equal(org_val[i], acl_els[i].value)
        self.tg.be.icon(attr=self.el['icon acl_ok']).click(1)
                        
        self.step.genStep('Click the icon of "tcp accel details" of the first rule.')
        acl_els = self.__clickAccelDetail(prio1)
        
        self.step.genStep('Verify configuration is updated.')
        for i in range(0, 18):
            assert_equal(new_val[i], acl_els[i].value)
        self.tg.be.icon(attr=self.el['icon acl_ok']).click(1)
            
        self.step.genStep("Select the other appliance of testbed.")
        other_app = ApMgmGlobals.getOtherAppliance()
        other_app_node_name = test_app = other_app['mgmt_addr'] + ' ' + '(' + other_app['name'].upper() + ')'
        DynaTreeGms().select(test_app)
        
        self.step.genStep("Select template %s, save and apply the setting." % temp)
        self.tg.selectTemplates([temp])
        assert_equal(self.drive_data["success_prompt"][0], self.tg.applyTemp(temp)[other_app['name'].upper()][temp])
        
        self.step.genStep("Get accel configuration of the appliance by Rest URL and verify they are right.")
        Sel().switchWindow(self.ap_win)
        rst_data = self.opt.getAccelDetailsByRest(other_app='yes')
        assert_equal(new_val, rst_data['map1'][str(prio1)])
        assert_equal(org_val, rst_data['map1'][str(prio2)])
        
        self.step.genStep('Click the icon of "tcp accel details" of the first rule.')
        Sel().switchWindow(self.gms_win)
        acl_els = self.__clickAccelDetail(prio1)
        
        self.step.genStep('Click button restore and verify the configuration is restored to default.')
        self.tg.be.icon(attr=self.el['icon reset']).click(1)
        for i in range(0, 18):
            assert_equal(org_val[i], acl_els[i].value)
        
        self.step.genStep('Click button cancel and verify the restore is canceled.')
        self.tg.be.icon(attr=self.el['icon acl_cancel']).click(1)
        acl_els = self.__clickAccelDetail(prio1)
        for i in range(0, 18):
            assert_equal(new_val[i], acl_els[i].value)
        
        self.step.genStep('Click restore and then click ok button.')
        self.tg.be.icon(attr=self.el['icon reset']).click(1)
        self.tg.be.icon(attr=self.el['icon acl_ok']).click(1)
        
        self.step.genStep('Click save and verify the configuration is restored.')
        btn_save = self.tg.be.button(ui_name=self.tg_el['button save'])
        btn_save.click()
        self.tg.waitWaitingDialogInvisiable()
        Sel().refresh()
        time.sleep(8)
        self.tg.selectTemplates([temp])
        acl_els = self.__clickAccelDetail(prio1)
        for i in range(0, 18):
            assert_equal(org_val[i], acl_els[i].value)
        self.tg.be.icon(attr=self.el['icon acl_cancel']).click(1)
            
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template group(%s)." % self.groupname)
            Sel().switchWindow(self.gms_win)
            self.tg.delTempGroup()
            self.tg.be.button(ui_name=self.tg_el['button apply_templates']).click(1)
            self.tg.be.button(ui_name=self.tg_el['button apply']).click(5)
            self.tg.be.icon(attr=self.tg_el['icon at_close']).click(2)
            LogoutGms().logout()
            Sel().switchWindow(self.ap_win)
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
