import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.ipsla,
    pytest.mark.test_ipsla_cancel
]
class TestIpslaCancel(unittest.TestCase):
    """
    VXOA-28151: Verify the function of button "Cancel" works well.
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
        self.address = self.drive_data['address'][0]
        self.keep_alive_interval = str(random.randint(1,5))
        self.up_threshold = str(random.randint(1,5))
        self.down_threshold = str(random.randint(1,30))
        self.interface = self.drive_data['interface'][0]
        self.interval = str(random.randint(1,30))
        self.priority1 = str(random.randint(1,100))
        self.priority2 = str(random.randint(1,100))
        self.comment1 = genRandomChar('alphabet', 8)
        self.comment2 = genRandomChar('alphabet', 8)
        
    def test_ipsla_cancel(self):
        self.add_btn = self.page.be.button(ui_name=self.page.el['button def_add'])
        self.apply_btn = self.page.be.button(ui_name=self.page.el['button def_apply'])
        self.cancel_btn = self.page.be.button(ui_name=self.page.el['button def_cancel'])
        
        self.step.genStep('Add IP SLA Rule #1 with below values.')
        self.page.tb.delete()
        self.add_btn.click(3)
        self.page.confIpsla(toggle=True,
                       monitor={self.page.el['select monitor']:self.monitor_options[1], self.page.el['textarea address']:self.address, self.page.el['select interface']:self.interface, self.page.el['inputbox keep_alive']:self.keep_alive_interval, self.page.el['inputbox up_threshold']:self.up_threshold, self.page.el['inputbox down_threshold']:self.down_threshold, self.page.el['inputbox interval']:self.interval},
                       down_action={self.page.el['select down_act']:self.down_action_options[5], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:self.priority1},
                       up_action={self.page.el['select up_act']:self.up_action_options[2], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:self.priority2},
                       comment=self.comment1)
        self.page.be.button(ui_name=self.page.el['button def_add'],section=self.page.el['section add_ipsla']).click(1)
        assert_true(self.apply_btn.is_enabled() == True and self.cancel_btn.is_enabled() == True)
        
        self.step.genStep('Click on button Apply.')
        self.apply_btn.click()
        self.page.waitWaitingDialogInvisiable()
        assert_true(self.apply_btn.is_enabled() == False and self.cancel_btn.is_enabled() == False)
        self.orig_rule = self.page.tb.data(columns=[self.page.el['table hdr_active'], self.page.el['table hdr_monitor'], self.page.el['table hdr_down_action'], self.page.el['table hdr_up_action'], self.page.el['table hdr_comment']])
        
        self.step.genStep('Add IP SLA Rule #2 with below values.')
        self.add_btn.click(3)
        self.page.confIpsla(toggle=True,
                       monitor={self.page.el['select monitor']:self.monitor_options[2], self.page.el['select interface']:self.interface, self.page.el['inputbox interval']:self.interval},
                       down_action={self.page.el['select down_act']:self.down_action_options[2], self.page.el['select interface']:self.interface},
                       up_action={self.page.el['select up_act']:self.up_action_options[4]},
                       comment=self.comment2)
        self.page.be.button(ui_name=self.page.el['button def_add'],section=self.page.el['section add_ipsla']).click(1)
        assert_true(self.apply_btn.is_enabled() == True and self.cancel_btn.is_enabled() == True)
        
        self.step.genStep('Click on button Cancel.')
        self.cancel_btn.click()
        assert_true(self.apply_btn.is_enabled() == False and self.cancel_btn.is_enabled() == False)
        
        self.step.genStep('Verify only the first rule is displayed.')
        cur_rule = self.page.tb.data(columns=[self.page.el['table hdr_active'], self.page.el['table hdr_monitor'], self.page.el['table hdr_down_action'], self.page.el['table hdr_up_action'], self.page.el['table hdr_comment']])
        assert_true(assertRecordsEqual(self.orig_rule, cur_rule))
        
        self.step.genStep('Add IP SLA Rule #2 with below values again.')
        self.add_btn.click(3)
        self.page.confIpsla(toggle=True,
                       monitor={self.page.el['select monitor']:self.monitor_options[2], self.page.el['select interface']:self.interface, self.page.el['inputbox interval']:self.interval},
                       down_action={self.page.el['select down_act']:self.down_action_options[2], self.page.el['select interface']:self.interface},
                       up_action={self.page.el['select up_act']:self.up_action_options[4]},
                       comment=self.comment2)
        self.page.be.button(ui_name=self.page.el['button def_add'],section=self.page.el['section add_ipsla']).click(1)
        
        self.step.genStep('Click on button Apply.')
        self.apply_btn.click()
        self.page.waitWaitingDialogInvisiable()
        self.after_rule = self.page.tb.data(columns=[self.page.el['table hdr_active'], self.page.el['table hdr_monitor'], self.page.el['table hdr_down_action'], self.page.el['table hdr_up_action'], self.page.el['table hdr_comment']])
        
        self.step.genStep('Delete the second rule.')
        self.page.tb(index=self.page.el['table hdr_comment'])
        self.page.tb.delete(row=self.comment2)
        
        self.step.genStep('Click on button Cancel.')
        self.cancel_btn.click()
        
        self.step.genStep('Verify the second rule is restored.')
        cur_rule = self.page.tb.data(columns=[self.page.el['table hdr_active'], self.page.el['table hdr_monitor'], self.page.el['table hdr_down_action'], self.page.el['table hdr_up_action'], self.page.el['table hdr_comment']])
        assert_true(assertRecordsEqual(self.after_rule, cur_rule))
        
        self.step.genStep('Update the first rule with below values.')
        self.page.tb.select(row=self.comment1, click=8)
        self.page.confIpsla(toggle=True,
                       monitor={self.page.el['select monitor']:self.monitor_options[0], self.page.el['select interface']:self.interface, self.page.el['inputbox interval']:self.interval},
                       down_action={self.page.el['select down_act']:self.down_action_options[7], self.page.el['select interface']:self.interface},
                       up_action={self.page.el['select up_act']:self.up_action_options[4]},
                       comment=self.comment1+'_updated')
        self.page.be.button(ui_name=self.page.el['button update'],section=self.page.el['section add_ipsla']).click(1)
        assert_true(self.apply_btn.is_enabled() == True and self.cancel_btn.is_enabled() == True)
        self.modify_rule = self.page.tb.data(columns=[self.page.el['table hdr_active'], self.page.el['table hdr_monitor'], self.page.el['table hdr_down_action'], self.page.el['table hdr_up_action'], self.page.el['table hdr_comment']])
        
        self.step.genStep('Verify rule is updated.')
        assert_false(assertRecordsEqual(self.after_rule, self.modify_rule))
        
        self.step.genStep('Click on button Cancel.')
        self.cancel_btn.click()
        
        self.step.genStep('Verify the updated rule is restored.')
        cur_rule = self.page.tb.data(columns=[self.page.el['table hdr_active'], self.page.el['table hdr_monitor'], self.page.el['table hdr_down_action'], self.page.el['table hdr_up_action'], self.page.el['table hdr_comment']])
        assert_true(assertRecordsEqual(self.after_rule, cur_rule))
        
    def tearDown(self):
        try:
            self.page.tb.delete()
            self.apply_btn.click()
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
