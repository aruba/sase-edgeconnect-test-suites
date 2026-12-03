import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.flowredirection,
    pytest.mark.test_flow_redirection_monitoruser,
    pytest.mark.monitoruser
]
class TestFlowRedirectionMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not apply any changes to Flow Redirection page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
            
    def test_flow_redirection_monitoruser(self):
        fr = FlowRedirection()
        self.step.genStep('Record the original setting.')
        orig_settings = [fr.be.checkbox(ui_name=fr.el['checkbox def_enable']).value, 
                         fr.be.inputbox(ui_name=fr.el['inputbox def_wait_time']).value, 
                         fr.be.select(ui_name=fr.el['select def_interface']).value,
                         fr.tb.data()]
        
        self.step.genStep('Make some changes.')
        fr.be.checkbox(ui_name=fr.el['checkbox def_enable']).set(random.choice([False, True]))
        fr.be.inputbox(ui_name=fr.el['inputbox def_wait_time']).set(random.randint(0,500))
        fr.be.select(ui_name=fr.el['select def_interface']).set(random.choice(fr.be.select(ui_name=fr.el['select def_interface']).options))
        fr.be.button(ui_name=fr.el['button def_add_entry']).click()
        fr.tb.set(value=[genIpAddr()[0]])
        
        self.step.genStep("Click 'Apply' button.")
        fr.be.button(ui_name=fr.el['button def_apply']).click(3)
        
        self.step.genStep("Verify the alert message is displayed.")
        msg_bar = fr.be.icon(attr=fr.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, fr.be.el['common_element']['text no_permission'])
        
        self.step.genStep("Verify the change is not applied.")
        fr.be.button(ui_name=fr.el['button refresh']).click(3)
        fr.be.button(ui_name=fr.el['button refresh']).click(3)
        curr_settings = [fr.be.checkbox(ui_name=fr.el['checkbox def_enable']).value, 
                         fr.be.inputbox(ui_name=fr.el['inputbox def_wait_time']).value, 
                         fr.be.select(ui_name=fr.el['select def_interface']).value,
                         fr.tb.data()]
        self.step.genInfo('orig_settings: %s, curr_settings: %s.' % (orig_settings, curr_settings))
        assert_equal(orig_settings, curr_settings)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
