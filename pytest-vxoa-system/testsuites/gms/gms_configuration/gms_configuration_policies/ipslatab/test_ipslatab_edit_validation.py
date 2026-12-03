import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.ipslatab,
    pytest.mark.test_ipslatab_edit_validation
]
class TestIpslaTabTabEditValidation(unittest.TestCase):
    """
    Validations for IP SLA tab Edit dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.app = ApMgmGlobals.getAppliance()
        self.app_name = self.app['mgmt_addr'] + ' ' + '(' + self.app['name'].upper() + ')'
        self.tree.select(self.app_name)
        self.menu = Menu()
        self.report = IpslaTab()
        self.report.vel = self.report.be.el['vxoa_conf_ipsla']
        self.common_el = self.report.be.el['common_element']
        self.monitor_options = self.drive_data['monitor']
        self.down_action_options = self.drive_data['down_action']
        self.up_action_options = self.drive_data['up_action']
        self.interface = self.drive_data['interface'][0]
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_IpslaTabTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
    
        self.settings = [[None, None, None, self.report.vel['text monitor_empty_msg']],
        [{self.report.vel['select monitor']: self.monitor_options[0]}, {self.report.vel['select down_act']: self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[4]}, self.report.vel['text interface_empty_msg']],
        [{self.report.vel['select monitor']: self.monitor_options[1]}, {self.report.vel['select down_act']: self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[4]}, self.report.vel['text invalid_address']],
        [{self.report.vel['select monitor']: self.monitor_options[1], self.report.vel['textarea address']:(lab_credentials.get('ip_0013') + ',')}, {self.report.vel['select down_act']: self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[4]}, self.report.vel['text invalid_address_host']],
        [{self.report.vel['select monitor']: self.monitor_options[1], self.report.vel['textarea address']:(lab_credentials.get('ip_0013'))}, {self.report.vel['select down_act']: self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[4]}, self.report.vel['text interface_empty_msg']],
        [{self.report.vel['select monitor']: self.monitor_options[1], self.report.vel['select interface']:self.interface, self.report.vel['inputbox keep_alive']:random.choice(['', '4djkfd'])}, {self.report.vel['select down_act']: self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[4]}, self.report.vel['text invalid_number']],
        [{self.report.vel['select monitor']: self.monitor_options[1], self.report.vel['inputbox keep_alive']:'1', self.report.vel['inputbox up_threshold']:random.choice(['', '4djkfd'])}, {self.report.vel['select down_act']: self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[4]}, self.report.vel['text invalid_number']],
        [{self.report.vel['select monitor']: self.monitor_options[1], self.report.vel['inputbox up_threshold']:'3', self.report.vel['inputbox down_threshold']:random.choice(['', '4djkfd'])}, {self.report.vel['select down_act']: self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[4]}, self.report.vel['text invalid_number']],
        [{self.report.vel['select monitor']: self.monitor_options[1], self.report.vel['inputbox down_threshold']:'30', self.report.vel['inputbox interval']:random.choice(['', '4djkfd'])}, {self.report.vel['select down_act']: self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[4]}, self.report.vel['text invalid_interval']],
        [{self.report.vel['select monitor']: self.monitor_options[2], self.report.vel['inputbox interval']:'30'}, {self.report.vel['select down_act']: self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[4]}, self.report.vel['text interface_empty_msg']],
        [{self.report.vel['select monitor']: self.monitor_options[2], self.report.vel['select interface']:self.interface}, {self.report.vel['select down_act']:self.down_action_options[-1]}, {self.report.vel['select up_act']: self.up_action_options[4]}, self.report.vel['text down_action_empty_msg']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[0]}, {self.report.vel['select up_act']: self.up_action_options[1]}, self.report.vel['text invalid_down_action_tunnel']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[1]}, {self.report.vel['select up_act']: self.up_action_options[1]}, self.report.vel['text invalid_tunnel']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[2]}, {self.report.vel['select up_act']: self.up_action_options[1]}, self.report.vel['text invalid_down_action_interface']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[7]}, {self.report.vel['select up_act']: self.up_action_options[1]}, self.report.vel['text invalid_down_action_interface']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[3]}, {self.report.vel['select up_act']: self.up_action_options[1]}, self.report.vel['text invalid_down_action_interface']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[5]}, {self.report.vel['select up_act']: self.up_action_options[1]}, self.report.vel['text invalid_down_action_interface']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[3], self.report.vel['select interface']:self.interface, self.report.vel['inputbox priority']:random.choice(['', '4djkfd'])}, {self.report.vel['select up_act']: self.up_action_options[1]}, self.report.vel['text invalid_priority']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[5], self.report.vel['select interface']:self.interface, self.report.vel['inputbox priority']:random.choice(['', '4djkfd'])}, {self.report.vel['select up_act']: self.up_action_options[1]}, self.report.vel['text invalid_priority']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[6], self.report.vel['inputbox delta']:random.choice(['', '4djkfd'])}, {self.report.vel['select up_act']: self.up_action_options[1]}, self.report.vel['text invalid_delta']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[0]}, self.report.vel['text invalid_up_action_tunnel']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[1]}, self.report.vel['text invalid_up_action_tunnel']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[2]}, self.report.vel['text invalid_up_action_interface']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[3]}, self.report.vel['text invalid_up_action_interface']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[2], self.report.vel['select interface']:self.interface, self.report.vel['inputbox priority']:random.choice(['', '4djkfd'])}, self.report.vel['text invalid_priority']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[3], self.report.vel['select interface']:self.interface, self.report.vel['inputbox priority']:random.choice(['', '4djkfd'])}, self.report.vel['text invalid_priority']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[4]}, {self.report.vel['select up_act']: self.up_action_options[5]}, self.report.vel['text invalid_match']],
        [{self.report.vel['select monitor']: self.monitor_options[2]}, {self.report.vel['select down_act']:self.down_action_options[3], self.report.vel['select interface']:self.interface, self.report.vel['inputbox priority']:'3'}, {self.report.vel['select up_act']: self.up_action_options[4]}, self.report.vel['text invalid_match']]]
        
        self.step.genStep("Click on button Add to open the IP SLA Rule dialog.")
        self.report.be.button(ui_name=self.report.vel['button def_add']).click(5)
        self.msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'], comment="Global Message Bar")
        self.msg_close = self.report.be.icon(attr=self.common_el['icon global_msg_close'], comment="Global Message Bar")
        
        for set_monitor, set_down_act, set_up_act, error in self.settings:
            self.step.genStep("Add rule with below settings:\nMonitor - %s.\nDown Action: %s.\nUp Action: %s." % (set_monitor, set_down_act, set_up_act))
            self.report.confIpsla(set_monitor, set_down_act, set_up_act)
            self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.report.vel['section add_ipsla']).click(3)
            self.step.genStep("Verify error msg '%s' is displayed." % error)
            assert_true(self.msg_bar.is_displayed())
            assert_equal(self.msg_bar.text, error)
            self.step.genInfo("Close the msg bar.")
            self.msg_close.click()
    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
