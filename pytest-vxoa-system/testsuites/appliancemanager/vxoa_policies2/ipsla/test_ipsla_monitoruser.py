import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.ipsla,
    pytest.mark.test_ipsla_monitoruser,
    pytest.mark.monitoruser
]
class TestIpslaMonitorUser(unittest.TestCase):
    """
    VXOA-28223: Verify monitor user can not apply any changes to IP SLA page.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitoruser"][0], self.drive_data["monitoruser"][1]))
        self.page = ConfIpsla()
        self.monitor_options = self.drive_data['monitor']
        self.down_action_options = self.drive_data['down_action']
        self.up_action_options = self.drive_data['up_action']
        self.address = self.drive_data['address'][0]
        self.keep_alive_interval = str(random.randint(1,5))
        self.up_threshold = str(random.randint(1,5))
        self.down_threshold = str(random.randint(1,30))
        self.interface = self.drive_data['interface'][0]
        self.interval = str(random.randint(1,30))
        self.priority1 = str(random.randint(1,100))
        self.priority2 = str(random.randint(1,100))
        self.comment1 = genRandomChar('alphabet', 8)
        
    def test_ipsla_monitoruser(self):
        self.add_btn = self.page.be.button(ui_name=self.page.el['button def_add'])
        self.apply_btn = self.page.be.button(ui_name=self.page.el['button def_apply'])
        self.cancel_btn = self.page.be.button(ui_name=self.page.el['button def_cancel'])
        
        self.step.genStep('Add IP SLA Rule #1 with below values.')
        self.add_btn.click(3)
        self.page.confIpsla(toggle=True,
                       monitor={self.page.el['select monitor']:self.monitor_options[1], self.page.el['textarea address']:self.address, self.page.el['select interface']:self.interface, self.page.el['inputbox keep_alive']:self.keep_alive_interval, self.page.el['inputbox up_threshold']:self.up_threshold, self.page.el['inputbox down_threshold']:self.down_threshold, self.page.el['inputbox interval']:self.interval},
                       down_action={self.page.el['select down_act']:self.down_action_options[5], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:self.priority1},
                       up_action={self.page.el['select up_act']:self.up_action_options[2], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:self.priority2},
                       comment=self.comment1)
        self.page.be.button(ui_name=self.page.el['button def_add'],section=self.page.el['section add_ipsla']).click(1)
        orig_rule = self.page.getIpslaRest()
        
        self.step.genStep('Click on button Apply.')
        self.apply_btn.click()
        self.page.waitWaitingDialogInvisiable()

        self.step.genStep('Verify msg "%s" is displayed.' % self.page.be.el['common_element']['text no_permission'])
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.page.be.el['common_element']['text no_permission'])
        
        self.step.genStep('Verify changes are not saved.')
        cur_rule = self.page.getIpslaRest()
        assert_true(assertRecordsEqual(orig_rule, cur_rule))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
