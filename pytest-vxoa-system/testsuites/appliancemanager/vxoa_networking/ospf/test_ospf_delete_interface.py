import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_delete_interface
]
class TestOSPFDeleteInterface(unittest.TestCase):
    """
    VXOA-44699:Verify interfaces added for OSPF can be deleted.
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.test_app)
        assert_true(Login().login())
        
    def test_ospf_delete_interface(self):
        self.step.genStep('Enable OSPF function.')
        self.ospf = ospf = ConfOspf()
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        
        router_id = self.drive_data['intf_ip'][1]
        self.step.genStep('Set the router ID as "{}"'.format(router_id))
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        
        self.step.genStep('Add a lan0 interface.')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        ospf.be.button(ui_name=ospf.el['button add'], section=dlg_sec).click(1)
        
        self.step.genStep('Add a wan0 interface.')
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        ospf.be.button(ui_name=ospf.el['button add'], section=dlg_sec).click(1)
        
        self.step.genStep('Apply and verify the two interfaces are added.')
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(60)
        ospf.be.button(ui_name=ospf.el['button refresh_hdr']).click(1)
        ospf.waitWaitingDialogInvisiable()
        tb_dt = ospf.tb.data()
        assert_equal(2, len(tb_dt))
        
        self.step.genStep('Click icon "X" to delete the first interface.')
        ospf.tb.delete(1)
        
        self.step.genStep('Verify only this interface is deleted from the table.')
        assert_equal(1, len(ospf.tb.data()))
        
        self.step.genStep('Verify button "Apply" and "Cancel" are enabled.')
        btn_apply = ospf.be.button(ui_name=ospf.el['button apply_ctn'])
        btn_cancel = ospf.be.button(ui_name=ospf.el['button cancel_ctn'])
        assert_true(btn_apply.is_enabled())
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Click button "Cancel" and verify the first interface is restored.')
        btn_cancel.click(1)
        assert_equal(2, len(ospf.tb.data()))
        
        self.step.genStep('Click icon "X" to delete the first interface and click button "Apply".')
        ospf.tb.delete(1)
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(0.6)
        
        self.step.genStep('Verify apply is successful and only this interface is deleted from web UI.')
        ospf.waitWaitingDialogInvisiable()
        assert_false(ospf.be.button(ui_name=ospf.el['button cancel_ctn']).is_enabled())
        assert_equal(1, len(ospf.tb.data()))
        
        self.step.genStep('Verify only this interface is deleted through checking REST URL.')
        assert_true(1, len(list(applianceGet(RestURL.OSPF_CONFIG_INTF).keys())))
        
        self.step.genStep('Click icon "X" for more than one interfaces.')
        ospf.tb.delete(1)
        
        self.step.genStep('Verify all the interfaces is deleted from the table.')
        assert_equal(0, len(ospf.tb.data()))
        
        self.step.genStep('Click button "Apply.')
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(0.8)
        
        self.step.genStep('Verify apply is successful and all the interfaces are deleted from web UI.')
        ospf.waitWaitingDialogInvisiable()
        assert_false(ospf.be.button(ui_name=ospf.el['button cancel_ctn']).is_enabled())
        assert_equal(0, len(ospf.tb.data()))
        
        self.step.genStep('Verify all the interfaces is deleted from checking REST URL.')
        assert_equal(0, len(list(applianceGet(RestURL.OSPF_CONFIG_INTF).keys())))
        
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
