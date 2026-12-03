import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgdns,
    pytest.mark.test_template_groups_dns_validation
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
        tg = TemplateGroups()
        menu = Menu()
        menu.open(tg.menu_nav[0],tg.menu_nav[1])
        tg_el = tg.be.el['gms_templates']
        el = tg.be.el['gms_templates_dns']
        tg.switchTemplate(tg.be.el['gms_templates']['link tn_dns'])
        
        self.step.genStep("Verify the validation of IP fields.")
        ip_fields = tg.be.dict_filter(el,['inputbox ns_'])
        neg_values = negValue("number",[0,255],True)
        for val in list(ip_fields.values()):
            target = tg.be.inputbox(ui_name=val,axes='following-sibling')
            self.step.genInfo("Verify the validation of %s." % val)
            for val in neg_values:
                target.set(val)
                assert_true(tg.be.text(ui_name=el['text invalid_ip_msg']).is_displayed())
            tg.be.button(ui_name=tg_el['button cancel']).click(1)
        
        self.step.genStep("Verify the domain name can not be empty.")
        tg.be.button(ui_name=el['button add']).click(1)
        tg.be.inputbox(ui_name=el['inputbox domain_name']).set('\ue003')
        assert_true(tg.be.text(ui_name=el['text empty_msg'],section=tg.be.icon(attr='globalMsg', comment='Global Message').loc).is_displayed())

        self.step.genStep("Verify the validation of %s field." % el['inputbox domain_name'])
        domain_name = genRandomChar('alphabet',8)
        tg.be.inputbox(ui_name=el['inputbox domain_name']).set('-%s' % (domain_name))
        error_msg = tg.be.icon(attr='globalMsg', comment='Global Message')
        assert_true(error_msg.is_displayed() and error_msg.text == el['text invalid_domain_name_msg'])

        domain_name = genRandomChar('alphabet',41)
        self.step.genStep("Set a domain name which has %s chars." % (len(domain_name)))
        tg.be.inputbox(ui_name=el['inputbox domain_name']).set(domain_name)
        time.sleep(2)
        assert_true(tg.be.text(ui_name=el['text max_chars_error_msg']).is_displayed())
        assert_false(tg.be.button(ui_name=el['button add']).is_enabled())
        tg.be.button(ui_name=tg_el['button cancel']).click(1)
        
        self.step.genStep("Verify the %s can not be duplicated." % el['inputbox domain_name'])
        domain_name = genRandomChar('alphabet',4)
        for i in range(2):
            tg.be.button(ui_name=el['button add']).click(1)
            tg.be.inputbox(ui_name=el['inputbox domain_name']).set(domain_name)
            time.sleep(1)
        assert_true(tg.be.text(ui_name=el['text dup_name_error_msg']).is_displayed())
        tg.be.button(ui_name=tg_el['button cancel']).click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
