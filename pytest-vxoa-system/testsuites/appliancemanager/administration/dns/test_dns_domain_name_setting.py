import pytest
from api.common.apmgm_dependency import *
import random
pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.dns,
    pytest.mark.test_dns_domain_name_setting
]
class TestDnsDomainNameSetting(unittest.TestCase):
    """
    Verify the Domain name can be set correctly.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dns = AdminDns()
        self.el = self.dns.be.el['vxoa_admin_dns']
        
    def __addDomainName(self,name):
        self.step.genInfo("Add a domain name: %s" % name)
        self.dns.be.button(ui_name=self.el['button def_add']).click(0.5)
        self.dns.tb.set(value=[name])
        time.sleep(0.5)
    
    def __saveAndVerify(self, name=None):
        self.step.genInfo("Verify the error message is not shown.")
        assert_false(self.dns.be.icon(attr='globalMsgTxt',comment='Error Message').is_displayed())
        
        self.step.genInfo("Verify '%s' and '%s' button are enabled." % (self.el['button apply'],self.el['button cancel']))
        assert_true(self.dns.be.button(ui_name=self.el['button apply'],section=self.dns.be.icon(attr=self.el['icon apply_container']).loc).is_enabled())
        assert_true(self.dns.be.button(ui_name=self.el['button cancel'],section=self.dns.be.icon(attr=self.el['icon apply_container']).loc).is_enabled())
        
        self.step.genInfo("Verify the settins can be saved.")
        self.dns.be.button(ui_name=self.el['button apply'],section=self.dns.be.icon(attr=self.el['icon apply_container']).loc).click(1)
        self.dns.be.wait(10).until(self.dns.be.ec.invisibility_of_element_located(self.dns.be.icon(attr=self.dns.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        assert_true(self.dns.be.text(ui_name=self.el['text apply_msg']).is_displayed())
        Sel().refresh()
        table = self.dns.tb.data(columns=self.dns.el['table domain_name'])
        self.step.genInfo(table)
        if name:
            for domain_name in name:
                assert_true([domain_name] in table)
        else:
            assert_equal(self.dns.tb.data,[])

    def test_dnsDomainNameSetting(self):
        self.dns.tb.delete()
        self.step.genStep("Set a domain name which contains letters, numbers, periods (.) and Hyphens (-).")
        name1 = '%s-%s' % (genRandomChar('alphabet',4),random.randint(1000,9999))
        name2 = '%s.%s' % (genRandomChar('alphabet',4),random.randint(1000,9999))
        for name in [name1,name2]:
            self.__addDomainName(name)
            self.__saveAndVerify([name])
        
        self.dns.tb.delete()
        domain_name = genRandomChar('alphabet',40)
        self.step.genStep("Set a domain name which has %s chars." % (len(domain_name)))
        self.__addDomainName(domain_name)
        self.__saveAndVerify([domain_name])
        
        self.dns.tb.delete()
        self.step.genStep("Add 6 domain names")
        domain_names = []
        for i in range(6):
            domain_names.append(genRandomChar('alphabet',8))
            self.__addDomainName(domain_names[-1])
        assert_false(self.dns.be.button(ui_name=self.el['button def_add']).is_enabled())
        self.__saveAndVerify(domain_names)
        
        self.step.genStep("Delete all domain names.")
        self.dns.tb.delete()
        self.dns.be.button(ui_name=self.el['button apply']).click(1)
        self.dns.be.wait(10).until(self.dns.be.ec.invisibility_of_element_located(self.dns.be.icon(attr=self.dns.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        self.step.genStep("Verify the table of domain names is empty.")
        assert_equal(self.dns.tb.data(),[])
        
    def tearDown(self):
        try:
            self.dns.clear_settings()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
