import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.ipsla,
    pytest.mark.test_ipsla_validations
]
class TestIpslaValidations(unittest.TestCase):
    """
    VXOA-28169: Validations for IP SLA Rules settings.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfIpsla()
        self.monitor_options = self.drive_data['monitor']
        self.down_action_options = self.drive_data['down_action']
        self.up_action_options = self.drive_data['up_action']
        self.interface = self.drive_data['interface'][0]
        self.settings = [[None, None, None, self.page.el['text monitor_empty_msg']],
        [{self.page.el['select monitor']: self.monitor_options[0]}, {self.page.el['select down_act']: self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[4]}, self.page.el['text interface_empty_msg']],
        [{self.page.el['select monitor']: self.monitor_options[1]}, {self.page.el['select down_act']: self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[4]}, self.page.el['text invalid_address']],
        [{self.page.el['select monitor']: self.monitor_options[1], self.page.el['textarea address']:(lab_credentials.get('ip_0013') + ',')}, {self.page.el['select down_act']: self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[4]}, self.page.el['text invalid_address_host']],
        [{self.page.el['select monitor']: self.monitor_options[1], self.page.el['textarea address']:(lab_credentials.get('ip_0013'))}, {self.page.el['select down_act']: self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[4]}, self.page.el['text interface_empty_msg']],
        [{self.page.el['select monitor']: self.monitor_options[1], self.page.el['select interface']:self.interface, self.page.el['inputbox keep_alive']:random.choice(['', '4djkfd'])}, {self.page.el['select down_act']: self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[4]}, self.page.el['text invalid_number']],
        [{self.page.el['select monitor']: self.monitor_options[1], self.page.el['inputbox keep_alive']:'1', self.page.el['inputbox up_threshold']:random.choice(['', '4djkfd'])}, {self.page.el['select down_act']: self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[4]}, self.page.el['text invalid_number']],
        [{self.page.el['select monitor']: self.monitor_options[1], self.page.el['inputbox up_threshold']:'3', self.page.el['inputbox down_threshold']:random.choice(['', '4djkfd'])}, {self.page.el['select down_act']: self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[4]}, self.page.el['text invalid_number']],
        [{self.page.el['select monitor']: self.monitor_options[1], self.page.el['inputbox down_threshold']:'30', self.page.el['inputbox interval']:random.choice(['', '4djkfd'])}, {self.page.el['select down_act']: self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[4]}, self.page.el['text invalid_interval']],
        [{self.page.el['select monitor']: self.monitor_options[2], self.page.el['inputbox interval']:'30'}, {self.page.el['select down_act']: self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[4]}, self.page.el['text interface_empty_msg']],
        [{self.page.el['select monitor']: self.monitor_options[2], self.page.el['select interface']:self.interface}, {self.page.el['select down_act']:self.down_action_options[-1]}, {self.page.el['select up_act']: self.up_action_options[4]}, self.page.el['text down_action_empty_msg']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[0]}, {self.page.el['select up_act']: self.up_action_options[1]}, self.page.el['text invalid_down_action_tunnel']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[1]}, {self.page.el['select up_act']: self.up_action_options[1]}, self.page.el['text invalid_tunnel']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[2]}, {self.page.el['select up_act']: self.up_action_options[1]}, self.page.el['text invalid_down_action_interface']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[7]}, {self.page.el['select up_act']: self.up_action_options[1]}, self.page.el['text invalid_down_action_interface']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[3]}, {self.page.el['select up_act']: self.up_action_options[1]}, self.page.el['text invalid_down_action_interface']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[5]}, {self.page.el['select up_act']: self.up_action_options[1]}, self.page.el['text invalid_down_action_interface']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[3], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:random.choice(['', '4djkfd'])}, {self.page.el['select up_act']: self.up_action_options[1]}, self.page.el['text invalid_priority']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[5], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:random.choice(['', '4djkfd'])}, {self.page.el['select up_act']: self.up_action_options[1]}, self.page.el['text invalid_priority']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[6], self.page.el['inputbox delta']:random.choice(['', '4djkfd'])}, {self.page.el['select up_act']: self.up_action_options[1]}, self.page.el['text invalid_delta']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[0]}, self.page.el['text invalid_up_action_tunnel']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[1]}, self.page.el['text invalid_up_action_tunnel']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[2]}, self.page.el['text invalid_up_action_interface']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[3]}, self.page.el['text invalid_up_action_interface']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[2], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:random.choice(['', '4djkfd'])}, self.page.el['text invalid_priority']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[3], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:random.choice(['', '4djkfd'])}, self.page.el['text invalid_priority']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[4]}, {self.page.el['select up_act']: self.up_action_options[5]}, self.page.el['text invalid_match']],
        [{self.page.el['select monitor']: self.monitor_options[2]}, {self.page.el['select down_act']:self.down_action_options[3], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:'3'}, {self.page.el['select up_act']: self.up_action_options[4]}, self.page.el['text invalid_match']]]
        
    def test_ipsla_validations(self):
        self.step.genStep("Click on button Add to open the IP SLA Rule dialog.")
        self.page.be.button(ui_name=self.page.el['button def_add']).click(3)
        self.msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'], comment="Global Message Bar")
        self.msg_close = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg_close'], comment="Global Message Bar")
        
        for set_monitor, set_down_act, set_up_act, error in self.settings:
            self.step.genStep("Add rule with below settings:\nMonitor - %s.\nDown Action: %s.\nUp Action: %s." % (set_monitor, set_down_act, set_up_act))
            self.page.confIpsla(set_monitor, set_down_act, set_up_act)
            self.page.be.button(ui_name=self.page.el['button def_add'], section=self.page.el['section add_ipsla']).click(3)
            self.step.genStep("Verify error msg '%s' is displayed." % error)
            assert_true(self.msg_bar.is_displayed())
            assert_equal(self.msg_bar.text, error)
            self.step.genInfo("Close the msg bar.")
            self.msg_close.click()
        
    def tearDown(self):
        try:
            self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['section add_ipsla']).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
