import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.dnstab,
    pytest.mark.test_dnstab_search
]
class TestDnsTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: wchen
    """
    def init(self):
        self.report = DnsTab()
    
    def config(self):
        self.tg.be.inputbox(ui_name=self.tg.be.el['gms_templates_dns']['inputbox ns_pri_dns'],axes='following-sibling').set(genIpAddr()[0])
        
    def test_dnsTabSearch(self):
        self.reportSearchTemp(config_req=True)
