import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.dns,
    pytest.mark.test_dns_ip_setting
]
class TestDnsIpSetting(unittest.TestCase):
    """
    DNS IP can be set correctly.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dns = AdminDns()
        self.el = self.dns.be.el['vxoa_admin_dns']
        
    def __verify(self, settings):
        for key,val in list(settings.items()):
            self.dns.be.inputbox(ui_name=key,axes='following-sibling').set(val)
        apply_button = self.dns.be.button(ui_name=self.el['button apply'],section=self.dns.be.icon(attr=self.el['icon apply_container']).loc)
        cancel_button = self.dns.be.button(ui_name=self.el['button cancel'],section=self.dns.be.icon(attr=self.el['icon apply_container']).loc)
        assert_true(apply_button.is_enabled())
        assert_true(cancel_button.is_enabled())
        apply_button.click(1)
        self.dns.be.wait(10).until(self.dns.be.ec.invisibility_of_element_located(self.dns.be.icon(attr=self.dns.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        assert_true(self.dns.be.text(ui_name=self.el['text apply_msg']).is_displayed())
        assert_false(apply_button.is_enabled())
        assert_false(cancel_button.is_enabled())
        
        self.step.genStep("Verify the settings are saved and correct.")
        for target in list(settings.keys()):
            current_value = self.dns.be.inputbox(ui_name=target,axes='following-sibling',section=self.dns.be.icon(attr=self.dns.el['icon dns_container']).xpath).value
            self.step.genInfo("The value of '%s' field: %s, expected value: %s" % (target,current_value,settings[target]))
            assert_equal(current_value,settings[target])
    
    def test_dnsIpSetting(self):
        self.step.genStep("Fill valid ip addresses to every DNS field.")
        ip_settings = {}
        for field in list(self.dns.be.dict_filter(self.el,['inputbox def_ns_']).values()):
            ip_settings[field] = genIpAddr()[0]
        self.step.genInfo("IP settings: %s" % ip_settings)
        self.__verify(ip_settings)
        
        self.step.genStep("Clear all IP fields.")
        for key in list(ip_settings.keys()):
            ip_settings[key] = ""
        self.step.genInfo("IP settings: %s" % ip_settings)
        self.__verify(ip_settings)
        
    def tearDown(self):
        try:
            self.dns.clear_settings()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
