import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.dns,
    pytest.mark.test_dns_validation
]
class TestDnsValidation(unittest.TestCase):
    """
    DNS negative validation test.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_dnsValidation(self):
        dns = AdminDns()
        el = dns.be.el['vxoa_admin_dns']
        
        self.step.genStep("Verify the validation of IP fields.")
        ip_fields = dns.be.dict_filter(el,['inputbox def_ns_'])
        neg_values = negValue("number",[0,255],True)
        for val in list(ip_fields.values()):
            target = dns.be.inputbox(ui_name=val,axes='following-sibling')
            self.step.genInfo("Verify the validation of %s." % val)
            for val in neg_values:
                target.set(val)
                assert_true(dns.be.text(ui_name=el['text invalid_ip_msg']).is_displayed())
            dns.be.button(ui_name=el['button cancel'],section=dns.be.icon(attr='applyContainer').loc).click(1)
        
        self.step.genStep("Verify the domain name can not be empty.")
        dns.be.button(ui_name=el['button def_add']).click(1)
        dns.tb.set(value=['\ue003'])
        assert_true(dns.be.text(ui_name=el['text empty_msg'],section=dns.be.icon(attr='globalMsg', comment='Global Message').loc).is_displayed())

        self.step.genStep("Verify the validation of %s field." % el['table domain_name'])
        domain_name = genRandomChar('alphabet',8)
        dns.tb.set(value=['-%s' % (domain_name)])
        error_msg = dns.be.icon(attr='globalMsg', comment='Global Message')
        assert_true(error_msg.is_displayed() and error_msg.text == el['text invalid_domain_name_msg'])

        domain_name = genRandomChar('alphabet',40)
        self.step.genStep("Set a domain name which has 41 chars.")
        dns.tb.set(value=[domain_name])
        time.sleep(1)
        dns.tb.select(column=el['table domain_name'], click=None)['loc'].find_element_by_tag_name('input').send_keys('a')
        
        assert_true(dns.be.text(ui_name=el['text max_chars_error_msg']).is_displayed())
        assert_false(dns.be.button(ui_name=el['button def_add']).is_enabled())
        assert_false(dns.be.button(ui_name=el['button apply']).is_enabled())
        dns.be.button(ui_name=el['button cancel'],section=dns.be.icon(attr=el['icon apply_container']).loc).click(1)
        
        self.step.genStep("Verify the %s can not be duplicated." % el['table domain_name'])
        domain_name = genRandomChar('alphabet',4)
        for i in range(2):
            dns.be.button(ui_name=el['button def_add']).click(1)
            dns.tb.set(value=[domain_name])
            time.sleep(1)
        assert_true(dns.be.text(ui_name=el['text dup_name_error_msg']).is_displayed())
        dns.be.button(ui_name=el['button cancel'],section=dns.be.icon(attr=el['icon apply_container']).loc).click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
