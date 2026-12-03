import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.dnstab,
    pytest.mark.test_dnstab_export
]
class TestDnsTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: wchen
    """
    def init(self):
        self.report = DnsTab()
        self.file_name = 'dnsReport-%m-%d-%Y.csv'
        
    def config(self):
        expect_data = {}
        for field in list(self.tg.be.dict_filter(self.tg.be.el['gms_templates_dns'],['inputbox ns_']).values()):
            expect_data[field] = genIpAddr()[0]
        self.step.genInfo("Add DNS servers: %s" % expect_data)
        for key,val in list(expect_data.items()):
            self.tg.be.inputbox(ui_name=key,axes='following-sibling').set(val)
        expect_data['domainname'] = []
        for i in range(6):
            expect_data['domainname'].append(genRandomChar('alphabet',8))
            self.step.genInfo("Add domain names: %s" % expect_data['domainname'][-1])
            self.tg.be.button(ui_name=self.tg.be.el['gms_templates_dns']['button add']).click()
            self.tg.tb.set(value=[expect_data['domainname'][-1]])
    
    def test_dnsTabExport(self):
        self.reportExportTemp(config_req=True)
