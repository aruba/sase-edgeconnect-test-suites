import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.vrrp,
    pytest.mark.test_vrrp_validation
]
class TestVRRPValidation(unittest.TestCase):
    """
    sel-789:Validation for 'Configuration - VRRP'
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_vrrp_validation(self):
        vrrp = VRRP()
        inf = 'lan0'
        self.step.genStep("Click Add VRRP button")
        vrrp.be.button(ui_name=vrrp.el['button def_add']).click(1)
        vrrp.tb.set(value={vrrp.el['table interface']: inf})
        msg_bar = vrrp.be.icon(attr=vrrp.be.el['common_element']['icon global_msg'], comment='Global Message')
        
        self.step.genStep("Input some invalid values to Group ID")
        for neg in negValue("number", [1,255], False):
            self.step.genInfo("Negative value: %s" % neg)
            vrrp.tb.set(value={vrrp.el['table group_id']: neg})
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, vrrp.el['text invalid_group_id'])
        gid = random.randint(101,255)
        vrrp.tb.set(value={vrrp.el['table group_id']: gid})
        
        self.step.genStep("Input some invalid values to Virtual IP")
        for neg in negValue("number", [0,0], True):
            self.step.genInfo("Negative value: %s" % neg)
            vrrp.tb.set(value={vrrp.el['table virtual_ip']: neg})
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, vrrp.el['text invalid_virtual_ip'])
        vip = genIpAddr()[0]
        vrrp.tb.set(value={vrrp.el['table virtual_ip']: vip})
        
        self.step.genStep("Input some invalid values to Advertisement Timer")
        for neg in negValue("number", [1,255], False):
            self.step.genInfo("Negative value: %s" % neg)
            vrrp.tb.set(value={vrrp.el['table ad_timer']: neg})
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, vrrp.el['text invalid_ad_timer'])
        vrrp.tb.set(value={vrrp.el['table ad_timer']: random.randint(1,255)})
        
        self.step.genStep("Input some invalid values to Priority")
        for neg in negValue("number", [1,254], False):
            self.step.genInfo("Negative value: %s" % neg)
            vrrp.tb.set(value={vrrp.el['table priority_conf']: neg})
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, vrrp.el['text invalid_priority'])
        vrrp.tb.set(value={vrrp.el['table priority_conf']: random.randint(1,254)})
        
        self.step.genStep("Input 9 characters to Authentication String")
        auth_str = genRandomChar('alphabet', 9)
        vrrp.tb.set(value={vrrp.el['table auth_string']: auth_str})
        vrrp.be.button(ui_name=vrrp.el['button def_apply']).click(1)
        vrrp.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, vrrp.el['text invalid_auth_str'] % auth_str)
        vrrp.tb.set(value={vrrp.el['table auth_string']: genRandomChar('alphabet', 8)})
        
        self.step.genStep("Add two entries with the same group id and interface")
        vrrp.be.button(ui_name=vrrp.el['button def_add']).click(1)
        vrrp.tb.set(value={vrrp.el['table group_id']: gid, vrrp.el['table virtual_ip']: genIpAddr()[0]})
        vrrp.be.button(ui_name=vrrp.el['button def_apply']).click(1)
        vrrp.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, vrrp.el['text err_same_gid_inf'] % (gid, inf))
        
        self.step.genStep("Add two entries with the same Virtual IP and interface")
        vrrp.tb.set(value={vrrp.el['table group_id']: random.randint(1,100), vrrp.el['table virtual_ip']: vip})
        vrrp.be.button(ui_name=vrrp.el['button def_apply']).click(1)
        vrrp.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, vrrp.el['text err_same_vip_inf'] % (vip, inf))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
