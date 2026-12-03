import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgdatetime,
    pytest.mark.test_tgdatetime_validation
]
class TestTGDateTimeValidation(unittest.TestCase):
    """
    Date/Time template validation
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg_el = self.tg.be.el['gms_templates']
        self.el = self.tg.be.el['gms_templates_datetime']
        
    def __verify_msg_btn(self, btn_status, msg=None):
        if msg:
            assert_true(self.global_msg.is_displayed())
            assert_equal(self.global_msg.text, msg)
        else:
            assert_false(self.global_msg.is_displayed())
        assert_true(self.tg.be.button(ui_name=self.el['button add']).is_enabled() == btn_status)
        
    def test_TGDateTimeValidation(self):
        self.step.genStep("Switch to '%s' template" % self.tg_el['link tn_datetime'])
        self.tg.switchTemplate(self.tg_el['link tn_datetime'])
        self.global_msg = self.tg.be.icon(attr=self.tg.be.el['common_element']['icon global_msg'])
        
        self.step.genStep("Select NTP Time Synchronization and verify button and message")
        self.tg.be.radiobutton(ui_name=self.el['radiobutton ntp'], ignore_hidden=True).set(True)
        self.__verify_msg_btn(True, self.el['text no_server_msg'])
        
        self.step.genStep("Add a valid IP, and verify button and message")
        ip = genIpAddr()[0]
        self.tg.be.button(ui_name=self.el['button add']).click()
        self.tg.tb.set(value={self.el['table hdr_server']: ip})
        self.__verify_msg_btn(True)
        self.step.genStep("Add the same IP, and verify button and message")
        self.tg.be.button(ui_name=self.el['button add']).click()
        self.tg.tb.set(value={self.el['table hdr_server']: ip})
        self.__verify_msg_btn(True, self.el['text duplicated_ip_msg'])
        
        self.step.genStep("Input some invalid IPs, and verify the button and message")
        neg_vals = negValue(valid_type="number", valid_range=[0,0])
        for neg in neg_vals:
            self.tg.tb.set(value={self.el['table hdr_server']: neg})
            self.step.genInfo("Testing invalid value: %s" % neg)
            self.__verify_msg_btn(False, self.el['text invalid_ip_msg'])
        self.step.genInfo("Testing invalid value: %s" % (lab_credentials.get('ip_2727')))
        self.tg.tb.set(value={self.el['table hdr_server']: (lab_credentials.get('ip_2727'))})
        self.__verify_msg_btn(False, self.el['text loopback_ip_msg'])
        self.step.genInfo("Testing invalid value: %s" % (lab_credentials.get('ip_3140')))
        self.tg.tb.set(value={self.el['table hdr_server']: (lab_credentials.get('ip_3140'))})
        self.__verify_msg_btn(False, self.el['text multicast_ip_msg'])
        
        self.step.genStep("Remove all servers and verify the button and message")
        self.tg.tb.delete()
        self.__verify_msg_btn(True, self.el['text no_server_msg'])
        
        self.step.genStep("Add 3 servers, and verify the button and message")
        for i in range(3):
            self.tg.be.button(ui_name=self.el['button add']).click()
            self.tg.tb.set(value={self.el['table hdr_server']: genIpAddr()[0]})
        self.__verify_msg_btn(False)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
