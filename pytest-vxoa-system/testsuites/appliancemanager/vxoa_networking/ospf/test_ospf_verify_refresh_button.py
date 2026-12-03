import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_verify_refresh_button
]
class TestOSPFVerifyRefreshButton(unittest.TestCase):
    """
    VXOA-44696:Verify button refresh works well in OSPF page.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.test_app = self.drive_data['test_apps'][1]
        ApMgmGlobals.APPLIANCE = ApMgmGlobals.getApplianceByIndex(self.test_app)
        assert_true(Login().login())
        
    def test_ospf_verify_refresh_button(self):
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
        ospf.be.button(ui_name=ospf.el['button apply_ctn']).click(3)
        ospf.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify table data for ospf neighbor is empty.')
        assert_equal([], ospf.tb_nb.data())
        
        self.step.genStep('Wait 2 minutes and verify "2 mins" is displayed behind refresh button.')
        time.sleep(120)
        assert_equal('2 mins', ospf.be.icon(attr=ospf.el['icon refresh_time']).text)
        
        self.step.genStep('Click refresh-button.')
        ospf.be.button(ui_name=ospf.el['button refresh_hdr']).click(8)
        
        self.step.genStep('Verify text "2 mins" disappeared.')
        assert_equal('', ospf.be.icon(attr=ospf.el['icon refresh_time']).text)
        
        self.step.genStep('Verify "State" of OSPF neighbor is updated.')
        assert_equal(['Full'], ospf.tb_nb.data(columns=[ospf.el['table nbr_state']], included=True)[0])
        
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
        
        
