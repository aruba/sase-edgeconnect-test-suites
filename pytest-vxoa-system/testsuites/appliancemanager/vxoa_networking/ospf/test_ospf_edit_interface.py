import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_edit_interface
]
class TestOSPFEditInterface(unittest.TestCase):
    """
    VXOA-44698:Verify interfaces added for OSPF can be edited.
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.test_app)
        assert_true(Login().login())
        
    def test_ospf_edit_interface(self):
        self.step.genStep('Enable OSPF function.')
        self.ospf = ospf = ConfOspf()
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        
        router_id = self.drive_data['intf_ip'][1]
        self.step.genStep('Set the router ID as "{}"'.format(router_id))
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        
        self.step.genStep('Add a lan0 interface and make sure the state comes to Full.')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        intf1 = 'lan0'
        ospf.be.select(ui_name=ospf.el['select interface'], axes='following', section=dlg_sec).set(intf1)
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], axes='following', section=dlg_sec).set(self.drive_data['area_id'][0])
        ospf.be.button(ui_name=ospf.el['button add'], axes='following', section=dlg_sec).click(1)
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(60)
        ospf.be.button(ui_name=ospf.el['button refresh_hdr']).click(1)
        ospf.waitWaitingDialogInvisiable()
        assert_equal(['Full'], ospf.tb_nb.data(columns=[ospf.el['table nbr_state']], included=True)[0])
        org_dt = ospf.tb.data()
        
        self.step.genStep('Click icon of "Edit" for one interface.')
        ospf.tb.select(1, ospf.el['table intf_edit'], 1)
        ospf.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify a dialog of "Edit Interface" is popped out.')
        assert_true(ospf.el['text edit_title'] in ospf.be.icon(attr=ospf.el['icon dialog_title']).text)
        
        self.step.genStep('Change some value of them and then click button "Update".')
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        intf2 = 'wan0'
        comment_chars = "Test interface:VXOA-44698"
        ospf.be.select(ui_name=ospf.el['select interface'], axes='following', section=dlg_sec).set(intf2)
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], axes='following', section=dlg_sec).set('255')
        ospf.be.inputbox(ui_name=ospf.el['inputbox cost'], axes='following', section=dlg_sec).set('2')
        ospf.be.inputbox(ui_name=ospf.el['inputbox priority'], axes='following', section=dlg_sec).set('2')
        ospf.be.text(ui_name=ospf.el['text down'], axes='following', section=dlg_sec).click()
        ospf.be.textarea(ui_name=ospf.el['inputbox comment'], axes='following', section=dlg_sec).set(comment_chars)
        ospf.be.button(ui_name=ospf.el['button update'], section=dlg_sec).click(1)
        
        self.step.genStep('Verify these value is upodated in interface-table and button apply and cancel are enabled.')
        assert_equal([['', intf2, 'Down', '0.0.0.255', '2', '2', comment_chars, '', '']], ospf.tb.data(columns=[ospf.el['table intf_state']], included=False))
        btn_apply = ospf.be.button(ui_name=ospf.el['button apply_ctn'])
        btn_cancel = ospf.be.button(ui_name=ospf.el['button cancel_ctn'])
        assert_true(btn_apply.is_enabled() and btn_cancel.is_enabled())
        
        self.step.genStep('Click button "Cancel".')
        btn_cancel.click()
        
        self.step.genStep('Verify these value is restored.')
        assert_equal(org_dt, ospf.tb.data())
        
        self.step.genStep('Reedit these value by clicking edit icon and then apply them.')
        ospf.tb.select(1, ospf.el['table intf_edit'], 1)
        ospf.waitWaitingDialogInvisiable()
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        ospf.be.select(ui_name=ospf.el['select interface'], axes='following', section=dlg_sec).set(intf2)
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], axes='following', section=dlg_sec).set('255')
        ospf.be.inputbox(ui_name=ospf.el['inputbox cost'], axes='following', section=dlg_sec).set('2')
        ospf.be.inputbox(ui_name=ospf.el['inputbox priority'], axes='following', section=dlg_sec).set('2')
        ospf.be.text(ui_name=ospf.el['text down'], axes='following', section=dlg_sec).click()
        ospf.be.textarea(ui_name=ospf.el['inputbox comment'], axes='following', section=dlg_sec).set(comment_chars)
        ospf.be.button(ui_name=ospf.el['button update'], section=dlg_sec).click(1)
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(1.5)
        ospf.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify these value is updated by checking web URL and rest API.')
        assert_equal([['', intf2, 'Down', '0.0.0.255', '2', '2', comment_chars, '', '']], ospf.tb.data(columns=[ospf.el['table intf_state']], included=False))
        rest_dt = applianceGet(RestURL.OSPF_CONFIG_INTF)
        assert_equal(list(rest_dt.keys())[0],intf2)
        assert_equal(rest_dt[intf2]['area'],'0.0.0.255')
        assert_equal(rest_dt[intf2]['cost'],2)
        assert_equal(rest_dt[intf2]['priority'],2)
        assert_equal(rest_dt[intf2]['adminStatus'],False)
        assert_equal(rest_dt[intf2]['comment'],comment_chars)
        org_dt = ospf.tb.data()
        
        self.step.genStep('Click icon of "Edit" for one interface and change some values, then click button "Close".')
        ospf.tb.select(1, ospf.el['table intf_edit'], 1)
        ospf.waitWaitingDialogInvisiable()
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        ospf.be.select(ui_name=ospf.el['select interface'], axes='following', section=dlg_sec).set(intf1)
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], axes='following', section=dlg_sec).set('253')
        ospf.be.inputbox(ui_name=ospf.el['inputbox cost'], axes='following', section=dlg_sec).set('3')
        ospf.be.inputbox(ui_name=ospf.el['inputbox priority'], axes='following', section=dlg_sec).set('3')
        ospf.be.icon(attr=ospf.el['icon up'], section=dlg_sec, attr_partial=True).click()
        ospf.be.textarea(ui_name=ospf.el['inputbox comment'], axes='following', section=dlg_sec).set('asdfasdf')
        ospf.be.button(ui_name=ospf.el['button close'], section=dlg_sec).click(1)
        
        self.step.genStep('Verify no settings is updated and button apply and cancel are disabled.')
        assert_equal(org_dt, ospf.tb.data())
        assert_false(btn_apply.is_enabled() or btn_cancel.is_enabled())
        
        self.step.genStep('Click icon of "Edit" for one interface and change some values, then click icon "X".')
        ospf.tb.select(1, ospf.el['table intf_edit'], 1)
        ospf.waitWaitingDialogInvisiable()
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        ospf.be.select(ui_name=ospf.el['select interface'], axes='following', section=dlg_sec).set(intf1)
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], axes='following', section=dlg_sec).set('253')
        ospf.be.inputbox(ui_name=ospf.el['inputbox cost'], axes='following', section=dlg_sec).set('3')
        ospf.be.inputbox(ui_name=ospf.el['inputbox priority'], axes='following', section=dlg_sec).set('3')
        ospf.be.icon(attr=ospf.el['icon up'], section=dlg_sec, attr_partial=True).click()
        ospf.be.textarea(ui_name=ospf.el['inputbox comment'], axes='following', section=dlg_sec).set('asdfasdf')
        ospf.be.icon(attr=ospf.el['icon close'], ignore_hidden=True, section=dlg_sec).click(1)
        
        self.step.genStep('Verify no settings is updated and button apply and cancel are disabled.')
        assert_equal(org_dt, ospf.tb.data())
        assert_false(btn_apply.is_enabled() or btn_cancel.is_enabled())
        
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
