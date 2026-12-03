import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.awart,
    pytest.mark.TestWCCPValidations
]
class TestWCCPValidations(unittest.TestCase):
    """
    Validations for "Group ID", "Router IP", "Weight", "Priority", duplication.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_WCCPValidations(self):
        wccp = WCCP()
        self.step.genStep('Add an entry.')
        wccp.be.button(ui_name=wccp.el['button def_add_sg']).click(1)
        
        invalid_tb_val = {wccp.el['table gid']:[[genRandomChar('alphabet',1), genRandomChar('spec_char',1), random.randint(51,255), wccp.el['text error_invalid_gid2']],
                                             [random.randint(0,50), random.randint(256,300), '\ue007', random.randint(51,255), wccp.el['text error_invalid_gid1']]],
                          wccp.el['table router_ip']:[[(lab_credentials.get('ip_2726')), genIpAddr()[0], wccp.el['text error_loopback_ip']],
                                                   [('224.0.0.0'), genIpAddr()[0], wccp.el['text error_multicast_ip']],
                                                   ['d', '5', '%', '1.1.1.256', genIpAddr()[0], wccp.el['text error_invalid_ip']]]}
        
        global_bar = wccp.be.icon(attr=wccp.be.el['common_element']['icon global_msg'])
        for key, vals in list(invalid_tb_val.items()):
            self.step.genStep('Validation for "%s".' % key)
            for val in vals:
                invalid_msg = val.pop()
                valid_val = val.pop()
                for i in val:
                    self.step.genStep('Input invalid value "%s".' % i)
                    wccp.tb.set(value={key:i})
                    self.step.genStep('Verify error msg "%s" is displayed.' % invalid_msg)
                    assert_true(global_bar.is_displayed())
                    assert_equal(global_bar.text, invalid_msg)
                    self.step.genStep('Input a valid one.')
                    wccp.tb.set(value={key:valid_val})
                    self.step.genStep('Verify invalid message is disappeared.')
                    assert_false(global_bar.is_displayed())
        
        self.step.genStep('Open "%s" dialog.' % wccp.el['table adv_settings'])
        wccp.be.icon(attr=wccp.el['icon detail'], section=wccp.tb.select(column=wccp.el['table adv_settings'])['xpath']).click(2)
        
        invalid_dlg_val = {wccp.el['inputbox sgd_weight']:[[genRandomChar('alphabet',1), genRandomChar('spec_char',1), wccp.el['text error_invalid_weight1']],
                                                           ['-1', '101', wccp.el['text error_invalid_weight2']]],
                           wccp.el['inputbox sgd_priority']:[[genRandomChar('alphabet',1), genRandomChar('spec_char',1), wccp.el['text error_invalid_priority1']],
                                                             ['-1', '256', wccp.el['text error_invalid_priority2']]]}
        
        for key, vals in list(invalid_dlg_val.items()):
            self.step.genStep('Validation for "%s".' % key)
            for val in vals:
                invalid_msg = val.pop()
                for i in val:
                    if key == wccp.el['inputbox sgd_weight']:n = 1
                    else:n =2
                    self.step.genStep('Input invalid value "%s".' % i)
                    wccp.be.inputbox(ui_name=key, num=n, section = wccp.el['section svr_grp_adv_settings']).set(i)
                    self.step.genStep('Click on button "%s".' % wccp.el['button ok'])
                    wccp.be.button(ui_name=wccp.el['button ok']).click()
                    self.step.genStep('Verify error msg "%s" is displayed.' % invalid_msg)
                    assert_true(global_bar.is_displayed())
                    assert_equal(global_bar.text, invalid_msg)
                    self.step.genStep('Close the global message bar.')
                    wccp.be.icon(attr=wccp.be.el['common_element']['icon global_msg_close'], section=global_bar.xpath)
        
        self.step.genStep('Close the dialog.')
        wccp.be.button(ui_name=wccp.el['button def_cancel'], section=wccp.be.icon(attr=wccp.el['icon details_dialog']).xpath).click(2)
        
        self.step.genStep('Add entries with duplicated group id.')
        gid = random.randint(51,255)
        wccp.be.button(ui_name=wccp.el['button def_add_sg']).click(1)
        wccp.tb.set(value={wccp.el['table gid']:gid})
        wccp.be.button(ui_name=wccp.el['button def_add_sg']).click(1)
        wccp.tb.set(value={wccp.el['table gid']:gid})
        
        self.step.genStep('Verify error message "%s" is displayed.' % wccp.el['text error_dup_gid'])
        assert_true(global_bar.is_displayed())
        assert_true(global_bar.text, wccp.el['text error_dup_gid'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
