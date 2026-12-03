import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.dnstab,
    pytest.mark.test_dnstab_template_link
]
class TestDnsTabTemplateLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify hyper link on DNS tab can navigate to the target page.
    author: wchen
    """
    def init(self):
        self.report = DnsTab()
        self.temp = self.tg.el['link tn_dns']
        
    def test_dnsTabTemplateLink(self):
        self.reportTemplateLinkTemp()
