import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.netflow,
    pytest.mark.TestNetflowMonitorUser,
    pytest.mark.monitoruser
]
class TestNetflowMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not apply any changes to Netflow page
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
            
    def test_netflowMonitorUser(self):
        nf = NetFlow()
        self.step.genStep("Verify the default elements are displayed")
        def_elements = nf.be.dict_filter(nf.ens, ['def_', 'button', 'checkbox', 'inputbox'])
        for key,name in list(def_elements.items()):
            assert_true(nf.be.auto_detect(element_type=key, ui_name=name).is_displayed())
        
        self.step.genStep("Verify the help content")
        nf.be.text(ui_name=nf.ens['text help']).click(2)
        assert_true(nf.be.icon(attr=nf.ens['icon help_content']).is_displayed())
        nf.be.text(ui_name=nf.ens['text help']).click(2)
        assert_false(nf.be.icon(attr=nf.ens['icon help_content']).is_displayed())
        
        self.step.genStep("Verify 'Apply','Cancel','Add' buttons are disabled")
        assert_false(nf.be.button(ui_name=nf.ens['button apply']).is_enabled())
        assert_false(nf.be.button(ui_name=nf.ens['button cancel']).is_enabled())
        assert_false(nf.be.button(ui_name=nf.ens['button def_add']).is_enabled())
        
        self.step.genStep("Make some changes")
        nf.be.switch(ui_name=nf.ens['switch def_flow_exp_en']).set(True)
        clts = nf.tb.data([nf.ens['table hdr_ip'], nf.ens['table hdr_port']])
        nf.be.button(ui_name=nf.ens['button def_add']).click()
        nf.tb.set(row=1, value={nf.ens['table hdr_ip']:genIpAddr()[0]})
        
        self.step.genStep("Click 'Apply' button and verify the error message is displayed")
        nf.be.button(ui_name=nf.ens['button apply']).click()
        nf.waitWaitingDialogInvisiable()
        assert_true(nf.be.text(ui_name=nf.ens['text err_no_permission']).is_displayed())
        
        self.step.genStep("Verify changes are not applied")
        rest_data = nf.parseNetFlowRest()
        assert_false(rest_data['Flow Exporting Enabled'])
        assert_true(assertRecordsEqual(clts, rest_data['Collectors']))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
