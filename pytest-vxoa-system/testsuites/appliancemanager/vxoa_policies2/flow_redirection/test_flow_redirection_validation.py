import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.flowredirection,
    pytest.mark.test_flow_redirection_validation
]
class TestFlowRedirectionValidation(unittest.TestCase):
    """
    Validations for wait time, PeerIP in Flow Redirection
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.fr = FlowRedirection()
        
    def test_flow_redirection_validation(self):
        self.step.genStep("Input an invalid value in '%s'." % self.fr.el['inputbox def_wait_time'])
        neg_val = negValue("number", [0,500])
        for val in neg_val:
            self.step.genInfo("Input '%s'." % val)
            self.fr.be.inputbox(ui_name=self.fr.el['inputbox def_wait_time'],axes='following-sibling',ignore_hidden=True).set(val)
            
            if isinstance(val,int) and val > 500:
                msg=self.fr.el['text wt_msg_less_than_500']
            elif val == '\ue003':
                msg=self.fr.el['text wt_msg_empty']
            else:
                msg=self.fr.el['text wt_msg_greater_than_0']
            self.step.genInfo("Verify the error message '%s' is displayed." % msg)
            self.fr.be.text(ui_name=msg).is_displayed()
        self.fr.be.button(ui_name=self.fr.el['button def_cancel']).click(1)
        
        self.step.genStep("Duplicate IP in the table.")
        dup_ip = genIpAddr()[0]
        for i in range(2):
            self.fr.be.button(ui_name=self.fr.el['button def_add_entry']).click()
            self.fr.tb.set(value={self.fr.el['table peer_ip']:dup_ip})
        self.step.genInfo("Verify the error message '%s' is displayed." % (self.fr.el['text msg_dup_ip'] % dup_ip))
        self.fr.be.button(ui_name=self.fr.el['button def_apply']).click(1)
        assert_true(self.fr.be.text(ui_name=self.fr.el['text msg_dup_ip'] % dup_ip).is_displayed())
        self.fr.tb.delete()
        
        self.step.genStep("Add more than 32 entries in the table.")
        for i in range(33):
            self.fr.be.button(ui_name=self.fr.el['button def_add_entry']).click()
        self.step.genInfo("Verify the error message '%s' is displayed." % self.fr.el['text msg_max_peer'])
        self.fr.be.text(ui_name=self.fr.el['text msg_max_peer']).is_displayed()
        
        self.step.genStep("Enter invalid values to '%s' field." % self.fr.el['table peer_ip'])
        neg_val = negValue("number", [0,0],True)
        neg_val.append('300.0.0.1')
        for val in neg_val:
            self.fr.tb.set(value={self.fr.el['table peer_ip']:val})
            self.step.genInfo("Verify the error message '%s' is displayed." % self.fr.el['text msg_ip_format'])
            self.fr.be.text(ui_name=self.fr.el['text msg_ip_format']).is_displayed()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
