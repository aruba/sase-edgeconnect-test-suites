import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_monitor_user_operation
]
class TestOSPFMonitorUserOperation(unittest.TestCase):
    """
    VXOA-44697:Verify operation on web page for OSPF in monitor user mode.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.test_app)
        assert_true(Login().login())
        
    def test_ospf_monitor_user_operation(self):
        self.step.genStep('Set up an OSPF router correctly and make it up.')
        self.ospf = ospf = ConfOspf()
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        router_id = self.drive_data['intf_ip'][1]
        self.step.genStep('Set the router ID as "{}"'.format(router_id))
        ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn']).set(router_id)
        ospf.be.button(ui_name=ospf.el['button add_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        dlg_sec = ospf.be.icon(attr=ospf.el['icon dialog_add_intf']).xpath
        ospf.be.select(ui_name=ospf.el['select interface'], section=dlg_sec).set(self.drive_data['intf_ip'][0])
        ospf.be.inputbox(ui_name=ospf.el['inputbox area_id'], section=dlg_sec).set(self.drive_data['area_id'][0])
        ospf.be.button(ui_name=ospf.el['button add'], section=dlg_sec).click(1)
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(30)
        
        self.step.genStep('Login VXOA using monitor mode and open page "OSPF Information".')
        assert_true(Login().login(self.drive_data['monitor_user'][0], self.drive_data['monitor_user'][1]))
        ospf = ConfOspf()
        
        self.step.genStep('Verify the status about OSPF router are showed correctly.')
        assert_true(ospf.be.switch(ui_name=ospf.el['switch enable_ospf']).value)
        assert_true(['', self.drive_data['intf_ip'][0], 'Up', self.drive_data['area_id'][0], '1', '1', '', '', ''], ospf.tb.data(columns=[ospf.el['table intf_state']], included=False)[0])
        
        self.step.genStep('Change some setting and click button ospfapply.')
        ospf.be.switch(ui_name=ospf.el['switch enable_ospf']).set(False)
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(2)
        
        self.step.genStep('Verify error message like "The request cannot be completed: you do not have sufficient privileges." is popped out.')
        assert_true(ospf.be.text(ui_name=ospf.be.el['common_element']['text no_permission']).is_displayed())
        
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
        
        
