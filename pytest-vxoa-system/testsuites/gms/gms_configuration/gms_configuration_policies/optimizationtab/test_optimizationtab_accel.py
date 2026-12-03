import pytest
from api.common.gms_apmgm_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_OptimizationTabAccel
]
class TestOptimizationTabAccel(unittest.TestCase):
    """
    Verify tcp acceleration details can be refreshed successfully.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.gms_win = Sel().getCurrentWindow()
        self.ap_win = Sel().openNewWindow()
        Sel().switchWindow(self.ap_win)
        self.other_app = ApMgmGlobals.getOtherAppliance()
        assert_true(LoginAp(self.other_app).login())
        self.opt = OptimizationAp()
        self.optel = dict(list(self.opt.ens.items())+list(self.opt.el.items()))
        
    def __clickAccelDetail(self, rule_pri):
        opt = self.opt
        optel = self.optel
        loc1 = opt.tb.select(row=rule_pri)['loc']
        opt.be.icon(attr=optel['icon accel_detail'], section=loc1).click(6)
        mss = opt.be.checkbox(ui_name=optel['checkbox adjust_mss'], axes='following')
        ppb = opt.be.checkbox(ui_name=optel['checkbox ppb'], axes='following')
        syn_opt = opt.be.checkbox(ui_name=optel['checkbox tcp_syn_opt'], axes='following')
        rp_or = opt.be.checkbox(ui_name=optel['checkbox tcp_rp_override'], axes='following')
        at_rst = opt.be.checkbox(ui_name=optel['checkbox tcp_auto_reset'], axes='following')
        ibl = opt.be.checkbox(ui_name=optel['checkbox tcp_ibl'], axes='following')
        e2e = opt.be.checkbox(ui_name=optel['checkbox e2efin'], axes='following')
        wws = opt.be.inputbox(ui_name=optel['inputbox wws'], axes='following')
        sld = opt.be.inputbox(ui_name=optel['inputbox sld'], axes='following')
        wcc = opt.be.select(ui_name=optel['select wcc'], axes='following')
        l2wb = opt.be.inputbox(ui_name=optel['inputbox l2wbuffer'], axes='following', ui_name_partial=True)
        w2lb = opt.be.inputbox(ui_name=optel['inputbox w2lbuffer'], axes='following', ui_name_partial=True)
        slowlan = opt.be.inputbox(ui_name=optel['inputbox slowlan_winpenalty'], axes='following')
        wsfclamp = opt.be.inputbox(ui_name=optel['inputbox lanside_wsfclamp'], axes='following')
        persistdrop = opt.be.inputbox(ui_name=optel['inputbox tcp_persistdrop'], axes='following')
        keepintvl = opt.be.inputbox(ui_name=optel['inputbox tcp_keepintvl'], axes='following', ui_name_partial=True)
        keepcnt = opt.be.inputbox(ui_name=optel['inputbox tcp_keepcnt'], axes='following', ui_name_partial=True)
        keepidle = opt.be.inputbox(ui_name=optel['inputbox tcp_keepidle'], axes='following', ui_name_partial=True) 
        return [mss, ppb, syn_opt, rp_or, at_rst, ibl, e2e, wws, sld, wcc, l2wb, w2lb, slowlan, wsfclamp, persistdrop, keepintvl, keepcnt, keepidle]
        
    def test_OptimizationTabAccel(self):
        self.step.genStep('Get accel options of one original rule.')
        opt = self.opt
        optel = self.optel
        act_map = opt.getActiveMapNameByRest(other_app='yes')
        org_rst = opt.getAccelDetailsByRest(other_app='yes')
        org_rule = random.choice(list(org_rst[act_map].keys()))
        org_val = org_rst[act_map][org_rule]
        
        self.rule_pri = str(random.randint(10000, 65534))
        self.step.genStep('Click "Add Rule" to create a new rule "%s".' % self.rule_pri)
        opt.be.button(ui_name=optel['button def_add_entry']).click()
        opt.tb.set(value={optel['table hdr_prio']:self.rule_pri})
        self.btn_apply = btn_apply = opt.be.button(ui_name=optel['button def_apply'])
        btn_apply.click()
        opt.waitWaitingDialogInvisiable()
        
        self.step.genStep('Click the link of "tcp accel details" of the new rule "%s".' % self.rule_pri)
        acl_els = self.__clickAccelDetail(self.rule_pri)
        accel_dg = opt.be.icon(attr=optel['icon accel_dialog'])
        
        self.step.genStep('Change the sub-window setting randomly and press Ok.')
        new_val = [False, False, False, False, True, True, False, str(random.choice(self.drive_data['accel_wws_range'])), str(random.choice(self.drive_data['accel_sld_range'])), \
                    str(random.choice(['standard', 'aggressive'])), str(random.choice(self.drive_data['accel_l2wb_range'])), str(random.choice(self.drive_data['accel_w2lb_range'])), \
                    str(random.choice(self.drive_data['accel_slowlan_range'])), str(random.choice(self.drive_data['accel_wsfclamp_range'])), str(random.choice(self.drive_data['accel_persistdrop_range'])), \
                    str(random.choice(self.drive_data['accel_keepintvl_range'])), str(random.choice(self.drive_data['accel_keepcnt_range'])), str(random.choice(self.drive_data['accel_keepidle_range']))]
        for i in range(0, 18):
            acl_els[i].set(new_val[i])
            time.sleep(0.5)
        btn_ok = opt.be.button(ui_name=optel['button acl_ok'], section=accel_dg.loc)
        btn_ok.click()
        
        self.step.genStep('Click apply and verify the message of applying successfully is showed.')
        btn_apply.click()
        opt.waitWaitingDialogInvisiable()
        assert_true(opt.be.text(ui_name=optel['text apply_success_msg']).is_displayed())
        
        self.step.genStep('Switch to gms window and select the other appliance of testbed.')
        Sel().switchWindow(self.gms_win)
        optab = OptimizationTabGms()
        menu = MenuGms()
        menu.open(optab.menu_nav[0],optab.menu_nav[1])
        other_app = self.other_app
        other_app_node_name = test_app = other_app['mgmt_addr'] + ' ' + '(' + other_app['name'].upper() + ')'
        DynaTreeGms().select(test_app)
        
        self.step.genStep('Click link of "tcp accel details" of the original rule and verify the option window is popped out.')
        acl_els = self.__clickAccelDetail(org_rule)
        accel_dg = optab.be.icon(attr=optab.el['icon accel_dialog'])
        assert_true(accel_dg.is_displayed())
        
        self.step.genStep('Verify the value of options are right.')
        assert_equal(org_val, optab.getAccelDetailCfg())
            
        self.step.genStep('Click icon "X" and verify the sub-window disappears.')
        optab.be.button(ui_name=optab.be.el['common_element']['button close_dialog'], section=optab.el['text accel_detail_title']).click(1)
        assert_false(accel_dg.is_displayed())
        
        self.step.genStep('Click the link of "tcp accel details" of the new rule.')
        optab.be.button(ui_name=optab.be.el['common_element']['button sel_an_act']).click(0.5)
        optab.be.link(ui_name=optab.be.el['common_element']['link refresh_from_app']).click(0.5)
        acl_els = self.__clickAccelDetail(self.rule_pri)
        
        self.step.genStep('Verify the value of options are right.')
        assert_equal(new_val, optab.getAccelDetailCfg())
        
        optab.be.button(ui_name=optab.be.el['common_element']['button close_dialog'], section=optab.el['text accel_detail_title']).click(1)
        
        self.step.genStep('Switch to app window and change the accel options of rule "%s" randomly, then, apply it.' % self.rule_pri)
        Sel().switchWindow(self.ap_win)
        new_val = [True, False, True, False, False, True, False, str(random.choice(self.drive_data['accel_wws_range'])), str(random.choice(self.drive_data['accel_sld_range'])), \
                    str(random.choice(['standard', 'aggressive'])), str(random.choice(self.drive_data['accel_l2wb_range'])), str(random.choice(self.drive_data['accel_w2lb_range'])), \
                    str(random.choice(self.drive_data['accel_slowlan_range'])), str(random.choice(self.drive_data['accel_wsfclamp_range'])), str(random.choice(self.drive_data['accel_persistdrop_range'])), \
                    str(random.choice(self.drive_data['accel_keepintvl_range'])), str(random.choice(self.drive_data['accel_keepcnt_range'])), str(random.choice(self.drive_data['accel_keepidle_range']))]
        acl_els = self.__clickAccelDetail(self.rule_pri)
        accel_dg = opt.be.icon(attr=optel['icon accel_dialog'])
        for i in range(0, 18):
            acl_els[i].set(new_val[i])
            time.sleep(0.5)
        btn_ok = opt.be.button(ui_name=optel['button acl_ok'], section=accel_dg.loc)
        btn_ok.click()
        btn_apply.click()
        opt.waitWaitingDialogInvisiable()
        
        self.step.genStep('Switch to gms window and click refresh button.')
        Sel().switchWindow(self.gms_win)
        time.sleep(5)
        optab.be.button(ui_name=optab.el['button def_refresh']).click(0.5)
        optab.waitProgressBarInvisiable()

        
        self.step.genStep('Verify value of accel options are updated in rule "%s".' % self.rule_pri)
        optab.be.button(ui_name=optab.be.el['common_element']['button sel_an_act']).click(0.5)
        optab.be.link(ui_name=optab.be.el['common_element']['link refresh_from_app']).click(0.5)
        acl_els = self.__clickAccelDetail(self.rule_pri)
        assert_equal(new_val, optab.getAccelDetailCfg())
        optab.be.button(ui_name=optab.be.el['common_element']['button close_dialog'], section=optab.el['text accel_detail_title']).click(1)
        
    def tearDown(self):
        try:
            self.step.genStep('Delete the rule and logout.')
            Sel().switchWindow(self.gms_win)
            LogoutGms().logout()
            Sel().switchWindow(self.ap_win)
            self.opt.tb.delete(row=self.rule_pri)
            self.btn_apply.click(0.5)
            self.opt.waitWaitingDialogInvisiable()
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
