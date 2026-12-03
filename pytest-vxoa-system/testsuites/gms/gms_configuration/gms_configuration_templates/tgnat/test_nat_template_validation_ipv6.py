import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnat,
    pytest.mark.test_TgNatValidationIpv6
]
class TestTgNatValidationIpv6(TgIpv6ValidationTemp,unittest.TestCase):
    """
    Verify IPv6 validation in Source IP/Subnet and Dest IP/Subnet -- Templates - NAT Policy
    author: bdong
    """
    def init(self):
        self.temp = self.page.el['link tn_nat']
        self.temp_el = self.page.be.el['gms_templates_nat']
        self.mc = self.temp_el['table hdr_match_criteria']
        
    def before(self):
        time.sleep(5)
        ctn_sec = self.page.be.icon(attr=self.temp_el['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.temp_el['icon adv_btn'], section=ctn_sec).click()
        
    def test_TgNatValidationIpv6(self):
        self.tgIpv6ValidationTemp()
