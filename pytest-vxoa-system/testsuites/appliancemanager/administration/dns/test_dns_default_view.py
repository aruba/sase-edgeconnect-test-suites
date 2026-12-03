import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.dns,
    pytest.mark.test_dns_default_view
]
class TestDnsDefaultView(unittest.TestCase):
    """
    Verify default view of Adminstrator - DNS page.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_dnsDefaultView(self):
        dns = AdminDns()
        el = dns.be.el['vxoa_admin_dns']
        self.step.genStep("Verify all elemens are displayed.")
        common_elements = dns.be.dict_filter(el,['text name_servers','text domain_names','inputbox def_ns_','button def_add','button apply','button cancel'])
        for key,val in list(common_elements.items()):
            self.step.genInfo("Verify the element '%s' is displayed." % val)
            assert_true(dns.be.auto_detect(element_type=key,ui_name=val,axes='following-sibling' if key.startswith('inputbox def_ns_') else None).is_displayed())
        
        self.step.genStep("Verify the '%s' table header is correct." % dns.el['text domain_names'])
        tb_header = dns.tb.header
        expected_tb_header = [dns.el['table domain_name'],'']
        self.step.genInfo("Expected table header: %s, actual table header: %s." % (expected_tb_header,tb_header))
        assert_equal(expected_tb_header,tb_header)
        
        self.step.genStep("Verify the status of all buttons are correct.")
        common_elements = dns.be.dict_filter(el,['button def_add','button apply','button cancel'])
        table_entry = len(dns.tb.data())
        for key,val in list(common_elements.items()):
            if key == 'button def_add' and table_entry < 6:
                self.step.genInfo("The 'Domain name' table entries is less than 6, Verify the element '%s' is enabled." % val)
                assert_true(dns.be.auto_detect(element_type=key,ui_name=val).is_enabled())
                continue
            self.step.genInfo("Verify the element '%s' is disenabled." % val)
            assert_false(dns.be.auto_detect(element_type=key,ui_name=val).is_enabled())
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
