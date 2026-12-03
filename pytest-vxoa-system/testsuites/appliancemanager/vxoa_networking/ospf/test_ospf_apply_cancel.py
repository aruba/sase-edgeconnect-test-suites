import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_apply_cancel
]
class TestOSPFApplyCancel(unittest.TestCase):
    """
    VXOA-44673:Verify buttons apply and cancel work well for OSPF.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.test_app)
        assert_true(Login().login())
        
    def test_ospf_apply_cancel(self):
        self.step.genStep('Set up an OSPF router.')
        self.ospf = ospf = ConfOspf()
        
        self.step.genStep('Verify button apply and cancel are disabled.')
        btn_apply = ospf.be.button(ui_name=ospf.el['button apply_ctn'])
        btn_cancel = ospf.be.button(ui_name=ospf.el['button cancel_ctn'])
        assert_false(btn_apply.is_enabled() or btn_cancel.is_enabled())
        
        self.step.genStep('Enable switch for OSPF')
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        
        self.step.genStep('Verify button "Apply" and "Cancel" are all displayed and enabled.')
        assert_true(btn_apply.is_enabled() and btn_cancel.is_enabled())
        
        self.step.genStep('Enable every thing and configure every thing and click button "Apply".')
        router_id = self.drive_data['intf_ip'][1]
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        ckb_rlr = ospf.be.checkbox(ui_name=ospf.el['checkbox rlrto_ctn'])
        ckb_rlr.set(True)
        ckb_rbr = ospf.be.checkbox(ui_name=ospf.el['checkbox rbrto_ctn'])
        ckb_rbr.set(True)
        ckb_rsr = ospf.be.checkbox(ui_name=ospf.el['checkbox rsrto_ctn'])
        ckb_rsr.set(True)
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        intf1 = self.drive_data['intf_ip'][0]
        ospf.be.select(ui_name=ospf.el['select interface'], axes='following', section=dlg_sec).set(intf1)
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], axes='following', section=dlg_sec).set(self.drive_data['area_id'][0])
        ospf.be.button(ui_name=ospf.el['button add'], axes='following', section=dlg_sec).click(1)
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(1.5)
        
        self.step.genStep('Verify message of applying successfully is popped out.')
        assert_true(ospf.be.text(ui_name=ospf.el['text apply_success']).is_displayed())
        
        self.step.genStep('Verify the configuration is saved successfully by checking rest url.')
        rest_dt = applianceGet(RestURL.OSPF_CONFIG_INTF)
        assert_equal(list(rest_dt.keys())[0],intf1)
        assert_equal(rest_dt[intf1]['area'],self.drive_data['area_id'][0])
        assert_equal(rest_dt[intf1]['cost'],1)
        assert_equal(rest_dt[intf1]['priority'],1)
        assert_equal(rest_dt[intf1]['adminStatus'],True)
        assert_equal(rest_dt[intf1]['comment'],'')
        sys_cfg = applianceGetByIndex(RestURL.OSPF_CONFIG_SYSTEM, self.drive_data['test_apps'][1])
        assert_equal(True, sys_cfg['redistLocal'])
        assert_equal(True, sys_cfg['redistBgp'])
        assert_equal(True, sys_cfg['redistSubnetShare'])
        assert_equal(router_id, sys_cfg['routerId'])
        assert_equal(True, sys_cfg['enable'])
        
        self.step.genStep('Change every setting.')
        time.sleep(3)
        ospf.tb.delete()
        ckb_rlr.set(False)
        ckb_rbr.set(False)
        ckb_rsr.set(False)
        en_ospf.set(False)
        
        self.step.genStep('Verify button "Apply" and "Cancel" are all displayed and enabled.')
        assert_true(btn_apply.is_enabled() and btn_cancel.is_enabled())
        
        self.step.genStep('Click button "Cancel".')
        btn_cancel.click()
        
        self.step.genStep('Verify button "Apply" and "Cancel" are all displayed and disabled.')
        assert_false(btn_apply.is_enabled() or btn_cancel.is_enabled())
        
        self.step.genStep('Verify every thing is restored by checking web UI.')
        assert_true(en_ospf.value)
        assert_true(ckb_rlr.value)
        assert_true(ckb_rsr.value)
        assert_true(ckb_rbr.value)
        assert_true(len(ospf.tb.data()) >= 1)
        
        self.step.genStep('Verify every thing is restored by checking rest URL.')
        rest_dt = applianceGet(RestURL.OSPF_CONFIG_INTF)
        assert_equal(list(rest_dt.keys())[0],intf1)
        assert_equal(rest_dt[intf1]['area'],self.drive_data['area_id'][0])
        assert_equal(rest_dt[intf1]['cost'],1)
        assert_equal(rest_dt[intf1]['priority'],1)
        assert_equal(rest_dt[intf1]['adminStatus'],True)
        assert_equal(rest_dt[intf1]['comment'],'')
        sys_cfg = applianceGetByIndex(RestURL.OSPF_CONFIG_SYSTEM, self.drive_data['test_apps'][1])
        assert_equal(True, sys_cfg['redistLocal'])
        assert_equal(True, sys_cfg['redistBgp'])
        assert_equal(True, sys_cfg['redistSubnetShare'])
        assert_equal(router_id, sys_cfg['routerId'])
        assert_equal(True, sys_cfg['enable'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Restore everything.')
            appliancePost(RestURL.OSPF_CONFIG_INTF, {})
            appliancePost(RestURL.OSPF_CONFIG_SYSTEM, self.ospf.disable_ospf_cfg)
            Sel().quit() 
        
        
