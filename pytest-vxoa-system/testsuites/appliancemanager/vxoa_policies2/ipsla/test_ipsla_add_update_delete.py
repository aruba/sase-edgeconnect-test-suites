import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.ipsla,
    pytest.mark.test_ipsla_add_update_delete
]
class TestIpslaAddUpdateDelete(unittest.TestCase):
    """
    VXOA-28140: Verify the IP SLA rules can be added, updated, deleted.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfIpsla()
        self.page.tb(index=self.page.el['table hdr_comment'])
        self.monitor_options = self.drive_data['monitor']
        self.down_action_options = self.drive_data['down_action']
        self.up_action_options = self.drive_data['up_action']
        self.interface = self.drive_data['interface'][1]
        self.sp = ApMgmGlobals.getAppliance()
        self.address = random.choice([self.drive_data['address'][0], self.sp['mgmt_addr']])
        self.keep_alive_interval = str(random.randint(1, 5))
        self.up_threshold = str(random.randint(1, 5))
        self.down_threshold = str(random.randint(1, 30))
        self.interval = str(random.randint(1, 30))
        self.delta = str(random.randint(1, 100))
        self.priority1 = str(random.randint(1, 100))
        self.priority2 = str(random.randint(1, 100))
        self.pt_tunnel1 = genRandomChar('alphabet', 8)
        self.pt_tunnel2 = genRandomChar('alphabet', 8)
        self.pt_tunnel = [self.pt_tunnel1, self.pt_tunnel2]
        self.comment1 = genRandomChar('alphabet', 8)
        self.comment2 = genRandomChar('alphabet', 8)
        self.comment3 = genRandomChar('alphabet', 8)
        self.spsession = ApplianceSession(self.sp)
        for i in range(len(self.pt_tunnel)):
            local_ip = GmsTestGlobals.getTestbed().testbed['parameters']['SP1_APPIP']
            self.spsession.execute("interface tunnel %s create %s %s 32 auto gre_ip" % (self.pt_tunnel[i], local_ip, genIpAddr()[0]))
            self.spsession.execute("interface tunnel %s admin up" % self.pt_tunnel[i])


    def test_ipsla_add_update_delete(self):
        # Add IP SLA Rules
        self.step.genStep('Add IP SLA Rule #1 with below values.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_add']).click(3)
        self.page.confIpsla(toggle=True,
                       monitor={self.page.el['select monitor']:self.monitor_options[0], self.page.el['select interface']:self.interface, self.page.el['inputbox interval']:self.interval},
                       down_action={self.page.el['select down_act']:self.down_action_options[0], self.page.el['select tunnel']:self.pt_tunnel1},
                       up_action={self.page.el['select up_act']:self.up_action_options[1], self.page.el['select tunnel']:self.pt_tunnel2},
                       comment=self.comment1)
        self.page.be.button(ui_name=self.page.el['button def_add'],section=self.page.el['section add_ipsla']).click(1)
        
        self.step.genStep('Add IP SLA Rule #2 with below values.')
        self.page.be.button(ui_name=self.page.el['button def_add']).click(3)
        self.page.confIpsla(toggle=True,
                       monitor={self.page.el['select monitor']:self.monitor_options[1], self.page.el['textarea address']:self.address, self.page.el['select interface']:self.interface, self.page.el['inputbox keep_alive']:self.keep_alive_interval, self.page.el['inputbox up_threshold']:self.up_threshold, self.page.el['inputbox down_threshold']:self.down_threshold, self.page.el['inputbox interval']:self.interval},
                       down_action={self.page.el['select down_act']:self.down_action_options[5], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:self.priority1},
                       up_action={self.page.el['select up_act']:self.up_action_options[2], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:self.priority2},
                       comment=self.comment2)
        self.page.be.button(ui_name=self.page.el['button def_add'],section=self.page.el['section add_ipsla']).click(1)
        
        self.step.genStep('Add IP SLA Rule #3 with below values.')
        self.page.be.button(ui_name=self.page.el['button def_add']).click(3)
        self.page.confIpsla(toggle=True,
                       monitor={self.page.el['select monitor']:self.monitor_options[2], self.page.el['select interface']:self.interface, self.page.el['inputbox interval']:self.interval},
                       down_action={self.page.el['select down_act']:self.down_action_options[2], self.page.el['select interface']:self.interface},
                       up_action={self.page.el['select up_act']:self.up_action_options[4]},
                       comment=self.comment3)
        self.page.be.button(ui_name=self.page.el['button def_add'],section=self.page.el['section add_ipsla']).click(1)
        
        self.step.genStep('Click on button Apply.')
        self.page.be.button(ui_name=self.page.el['button def_apply']).click()
        
        self.step.genStep('Verify msg "%s" is displayed.' % self.page.el['text success_msg'])
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        self.page.be.wait(20).until(self.page.be.ec.visibility_of_element_located(msg_bar.xpath))
        assert_equal(msg_bar.text, self.page.el['text success_msg'])
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify 3 rules are added via checking rest data.')
        time.sleep(60)
        self.page.be.button(ui_name=self.page.el['button refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        assert_equal(len(self.page.tb.data()), 3)
        exp_rules = [[True, self.monitor_options[0], self.interface, self.interval, self.down_action_options[0], self.pt_tunnel1, self.up_action_options[1], self.pt_tunnel2, self.comment1, 'Up'],
                     [True, self.monitor_options[1], self.address, self.interface, self.keep_alive_interval, self.up_threshold, self.down_threshold, self.interval, self.down_action_options[5], self.priority1, self.interface, self.up_action_options[2], self.priority2, self.interface, self.comment2, 'Up'],
                     [True, self.monitor_options[2], self.interface, self.interval, self.down_action_options[2], self.interface, self.up_action_options[4], self.comment3, 'Down']]
        act_rules = self.page.getIpslaRest()
        self.step.genInfo('Exp: %s, act: %s.' % (exp_rules, act_rules))
        assert_true(assertRecordsEqual(exp_rules, act_rules))
        
        # Update IP SLA Rules
        self.step.genStep("Click on Rule #1 to update the settings.")
        self.page.tb.select(row=self.comment1, column=self.page.el['table hdr_comment'], click=8)
        self.page.confIpsla(toggle=False,
                            monitor={self.page.el['select monitor']:self.monitor_options[2], self.page.el['select interface']:self.interface, self.page.el['inputbox interval']:self.interval},
                            down_action={self.page.el['select down_act']:self.down_action_options[6], self.page.el['inputbox delta']:self.delta},
                            up_action={self.page.el['select up_act']:self.up_action_options[4]},
                            comment=self.comment1+"_updated")
        self.page.be.button(ui_name=self.page.el['button update'],section=self.page.el['section add_ipsla']).click(2)
        
        self.step.genStep("Click on Rule #2 to update the settings.")
        self.page.tb.select(row=self.comment2, column=self.page.el['table hdr_comment'], click=8)
        self.page.confIpsla(toggle=False,
                            monitor={self.page.el['select monitor']:self.monitor_options[0], self.page.el['select interface']:self.interface, self.page.el['inputbox interval']:self.interval},
                            down_action={self.page.el['select down_act']:self.down_action_options[4]},
                            up_action={self.page.el['select up_act']:self.up_action_options[4]},
                            comment=self.comment2+"_updated")
        self.page.be.button(ui_name=self.page.el['button update'],section=self.page.el['section add_ipsla']).click(2)
        
        self.step.genStep("Click on Rule #3 to update the settings.")
        self.page.tb.select(row=self.comment3, column=self.page.el['table hdr_comment'], click=8)
        self.page.confIpsla(toggle=False,
                            monitor={self.page.el['select monitor']:self.monitor_options[1], self.page.el['textarea address']:self.address, self.page.el['select interface']:self.interface, self.page.el['inputbox keep_alive']:self.keep_alive_interval, self.page.el['inputbox up_threshold']:self.up_threshold, self.page.el['inputbox down_threshold']:self.down_threshold, self.page.el['inputbox interval']:self.interval},
                            down_action={self.page.el['select down_act']:self.down_action_options[3], self.page.el['select interface']:self.interface, self.page.el['inputbox priority']:self.priority1},
                            up_action={self.page.el['select up_act']:self.up_action_options[5]},
                            comment=self.comment3+"_updated")
        self.page.be.button(ui_name=self.page.el['button update'],section=self.page.el['section add_ipsla']).click(2)
        
        self.step.genStep('Click on button Apply.')
        self.page.be.button(ui_name=self.page.el['button def_apply']).click()
        
        self.step.genStep('Verify msg "%s" is displayed.' % self.page.el['text success_msg'])
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        self.page.be.wait(20).until(self.page.be.ec.visibility_of_element_located(msg_bar.xpath))
        assert_equal(msg_bar.text, self.page.el['text success_msg'])
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify 3 rules are updated via checking rest data.')
        self.page.be.button(ui_name=self.page.el['button refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        assert_equal(len(self.page.tb.data()), 3)
        exp_rules = [[False, self.monitor_options[2], self.interface, self.interval, self.down_action_options[6], self.delta, self.up_action_options[4], self.comment1+"_updated", 'Deactivated'],
                     [False, self.monitor_options[0], self.interface, self.interval, self.down_action_options[4], self.up_action_options[4], self.comment2+"_updated", 'Deactivated'],
                     [False, self.monitor_options[1], self.address, self.interface, self.keep_alive_interval, self.up_threshold, self.down_threshold, self.interval, self.down_action_options[3], self.priority1, self.interface, self.up_action_options[5], self.comment3+"_updated", 'Deactivated']]
        act_rules = self.page.getIpslaRest()
        self.step.genInfo('Exp: %s, act: %s.' % (exp_rules, act_rules))
        assert_true(assertRecordsEqual(exp_rules, act_rules))
        
        # Delete IP SLA Rules
        del_comment = random.choice(exp_rules)[-2]
        self.step.genStep('Delete rule with comment %s.' % del_comment)
        self.page.tb(index=self.page.el['table hdr_comment'])
        self.page.tb.delete(row=del_comment)
        
        self.step.genStep('Click on button Apply.')
        self.page.be.button(ui_name=self.page.el['button def_apply']).click()
        
        self.step.genStep('Verify msg "%s" is displayed.' % self.page.el['text success_msg'])
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        self.page.be.wait(20).until(self.page.be.ec.visibility_of_element_located(msg_bar.xpath))
        assert_equal(msg_bar.text, self.page.el['text success_msg'])
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify 1 rule is deleted via checking rest data.')
        self.page.be.button(ui_name=self.page.el['button refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        assert_equal(len(self.page.tb.data()), 2)
        exp_rules = [x for x in exp_rules if del_comment not in x]
        act_rules = self.page.getIpslaRest()
        self.step.genInfo('Exp: %s, act: %s.' % (exp_rules, act_rules))
        assert_true(assertRecordsEqual(exp_rules, act_rules))
        
        self.step.genStep('Delete all rules.')
        self.page.tb.delete()
        
        self.step.genStep('Click on button Apply.')
        self.page.be.button(ui_name=self.page.el['button def_apply']).click()
        
        self.step.genStep('Verify msg "%s" is displayed.' % self.page.el['text success_msg'])
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        self.page.be.wait(20).until(self.page.be.ec.visibility_of_element_located(msg_bar.xpath))
        assert_equal(msg_bar.text, self.page.el['text success_msg'])
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify all rules are deleted via checking rest data.')
        self.page.be.button(ui_name=self.page.el['button refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        assert_equal(len(self.page.tb.data()), 0)
        exp_rules = []
        act_rules = self.page.getIpslaRest()
        self.step.genInfo('Exp: %s, act: %s.' % (exp_rules, act_rules))
        assert_equal(exp_rules, act_rules)
        
    def tearDown(self):
        try:
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click()
            self.page.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            for tunnel in self.pt_tunnel:
                self.spsession.execute("no interface tunnel %s" % tunnel)
            self.spsession.close()
            Sel().quit()
