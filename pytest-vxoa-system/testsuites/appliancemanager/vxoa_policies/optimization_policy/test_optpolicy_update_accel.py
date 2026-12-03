import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.TestOptPolicyUpdateAccel
]
class TestOptPolicyUpdateAccel(unittest.TestCase):
    """
    Verify tcp acceleration details can be updated.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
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
        
    def test_optPolicyUpdateAccel(self):
        self.step.genStep('Add a new map.')
        opt = self.opt = Optimization()
        optel = self.optel = dict(list(self.opt.ens.items())+list(self.opt.el.items()))
        cur_map = genRandomChar('alphabet', 8)
        self.opt.addMap(cur_map)
        apply_container = opt.be.icon(attr=optel['section apply_container']).loc
        btn_apply = self.btn_apply = opt.be.button(ui_name=optel['button apply'], section=apply_container)
        btn_apply.click()
        opt.waitWaitingDialogInvisiable()
        
        self.step.genStep('Add a new rule in the map.')
        opt.be.button(ui_name=optel['button add_rule']).click()
        self.rule_pri = str(random.randint(10000, 65534))
        opt.tb.set(value={optel['table hdr_prio']:self.rule_pri})
        btn_apply.click()
        opt.waitWaitingDialogInvisiable()
        
        self.step.genStep('Click the link of "tcp accel details" of new rule.')
        self.__clickAccelDetail(self.rule_pri)
        
        self.step.genStep('Verify the dialog for configuring tcp acceleration is popped out.')
        accel_dg = opt.be.icon(attr=optel['icon accel_dialog'])
        assert_true(accel_dg.is_displayed())
        
        self.step.genStep('Click icon "X" and verify the dialog disappears.')
        self.close_icon = opt.be.button(ui_name=opt.be.el['common_element']['button textarea_close'], section=optel['text accel_detail_title'])
        self.close_icon.click()
        assert_false(accel_dg.is_displayed())
        
        self.step.genStep('Click the link of "tcp accel details" of new rule.')
        acl_els = self.__clickAccelDetail(self.rule_pri)
        accel_dg = opt.be.icon(attr=optel['icon accel_dialog'])
        
        self.step.genStep('Change the dialog setting randomly and press Ok.')
        org_val = [True, True, True, True, False, False, True, '8', '9', 'optimized', '64000', '64000', '1', '0', '120', '30', '8', '600']
        org_val_def = [True, True, True, True, False, False, True, '8', '9', 'optimized', '4000', '4000', '1', '0', '120',
                   '30', '8', '600']
        new_val = [False, False, False, False, True, True, False, str(random.choice(self.drive_data['accel_wws_range'])), str(random.choice(self.drive_data['accel_sld_range'])), \
                    str(random.choice(['standard', 'aggressive'])), str(random.choice(self.drive_data['accel_l2wb_range'])), str(random.choice(self.drive_data['accel_w2lb_range'])), \
                    str(random.choice(self.drive_data['accel_slowlan_range'])), str(random.choice(self.drive_data['accel_wsfclamp_range'])), str(random.choice(self.drive_data['accel_persistdrop_range'])), \
                    str(random.choice(self.drive_data['accel_keepintvl_range'])), str(random.choice(self.drive_data['accel_keepcnt_range'])), str(random.choice(self.drive_data['accel_keepidle_range']))]
        
        for i in range(0, 18):
            acl_els[i].set(new_val[i])
            time.sleep(0.5)
        btn_ok = opt.be.button(ui_name=optel['button acl_ok'], section=accel_dg.loc)
        btn_ok.click()

        self.step.genStep('Verify the dialog is closed.')
        assert_false(accel_dg.is_displayed())
        
        self.step.genStep('Verify the buttons "Apply" and "Cancel" are enabled.')
        btn_cancel = opt.be.button(ui_name=optel['button cancel'], section=apply_container)
        assert_true(btn_apply.is_enabled())
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Click button Cancel and then open the dialog again.')
        btn_cancel.click()
        sel_map = opt.be.select(ui_name=optel['select select_map']).set(cur_map)
        acl_els = self.__clickAccelDetail(self.rule_pri)
        accel_dg = opt.be.icon(attr=optel['icon accel_dialog'])
        
        self.step.genStep('Verify the configuration is canceled.')
        for i in range(0, 18):
            assert_equal(org_val[i], acl_els[i].value)
        
        self.step.genStep('Change the dialog setting randomly and press Ok.')
        for i in range(0, 18):
            acl_els[i].set(new_val[i])
            time.sleep(0.5)
        btn_ok = opt.be.button(ui_name=optel['button acl_ok'], section=accel_dg.loc)
        btn_ok.click()
        
        self.step.genStep('Click apply and verify the message of applying successfully is showed.')
        btn_apply.click()
        opt.waitWaitingDialogInvisiable()
        assert_true(opt.be.text(ui_name=optel['text apply_success_msg']).is_displayed())
        
        self.step.genStep('Verify the buttons "Apply" and "Cancel" are disabled.')
        assert_false(btn_apply.is_enabled())
        assert_false(btn_cancel.is_enabled())
        
        self.step.genStep('verify the acceleration configuration is updated through checking Rest data.')
        rest_data = opt.getAccelDetailsByRest()[cur_map][self.rule_pri]
        self.step.genInfo('Rest data is %s' % rest_data)
        assert_equal(rest_data, new_val)
        
        self.step.genStep('Click the link of "tcp accel details" of default rule and verify the configuration is not updated.')
        acl_els = self.__clickAccelDetail('65535')
        for i in range(0, 18):
            assert_equal(org_val_def[i], acl_els[i].value)
        opt.be.button(ui_name=optel['button acl_ok'], section=accel_dg.loc).click(1)
                        
        self.step.genStep('Click the link of "tcp accel details" of the new rule.')
        acl_els = self.__clickAccelDetail(self.rule_pri)
        accel_dg = opt.be.icon(attr=optel['icon accel_dialog'])
        
        self.step.genStep('Verify configuration is updated.')
        for i in range(0, 18):
            assert_equal(new_val[i], acl_els[i].value)
        
        self.step.genStep('Click button restore and verify the configuration is restored to default.')
        opt.be.button(ui_name=optel['button reset'], section=accel_dg.loc).click(1)
        for i in range(0, 18):
            assert_equal(org_val_def[i], acl_els[i].value)
        
        self.step.genStep('Click button cancel and verify the restore is canceled.')
        opt.be.button(ui_name=optel['button acl_cancel'], section=accel_dg.loc).click(1)
        acl_els = self.__clickAccelDetail(self.rule_pri)
        accel_dg = opt.be.icon(attr=optel['icon accel_dialog'])
        for i in range(0, 18):
            assert_equal(new_val[i], acl_els[i].value)
        
        self.step.genStep('Click restore button and then click ok button.')
        opt.be.button(ui_name=optel['button reset'], section=accel_dg.loc).click(1)
        opt.be.button(ui_name=optel['button acl_ok'], section=accel_dg.loc).click(1)
        
        self.step.genStep('Click button apply and verify the configuration is restore through checking rest data.')
        btn_apply.click()
        opt.waitWaitingDialogInvisiable()
        assert_true(opt.be.text(ui_name=optel['text apply_success_msg']).is_displayed())
        rest_data = opt.getAccelDetailsByRest()[cur_map][self.rule_pri]
        assert_equal(rest_data, org_val_def)
        
    def tearDown(self):
        try:
            self.step.genStep('Delete the new map.')
            try:
                self.close_icon.click(0.5)
            except Exception as e:
                pass
            self.opt.delMap()
            self.btn_apply.click()
            self.opt.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
