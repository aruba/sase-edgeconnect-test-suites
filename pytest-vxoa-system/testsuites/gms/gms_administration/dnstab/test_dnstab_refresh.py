import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.dnstab,
    pytest.mark.test_dnstab_refresh
]
class TestDnsTabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button.
    author: wchen
    """
    def init(self):
        self.report = DnsTab()
    
    def config(self):
        self.tgel = self.tg.be.el['gms_templates_dns']
        self.settings = {}
        for field in list(self.tg.be.dict_filter(self.tgel,['inputbox ns_']).values()):
            self.settings[field] = genIpAddr()[0]
        self.settings[self.tgel['inputbox domain_name']] = []
        for i in range(6):
            self.settings[self.tgel['inputbox domain_name']].append(genRandomChar('alphabet',8))
        for key,val in list(self.settings.items()):
            if key != self.tgel['inputbox domain_name']:
                self.tg.be.inputbox(ui_name=key,axes='following-sibling').set(val)
            else:
                self.tg.tb.delete()
                for name in self.settings[self.tgel['inputbox domain_name']]:
                    self.tg.be.button(ui_name=self.tgel['button add']).click(0.5)
                    self.tg.tb.set(value={self.tgel['inputbox domain_name']:name})
    
    def test_dnsTabRefresh(self):
        self.reportRefreshTemp()
