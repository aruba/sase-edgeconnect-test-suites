import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.dnstab,
    pytest.mark.test_dnstab_selecting_different_appliances
]
class TestDnsTabSelectingDifferentAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify DNS report is displayed correctly when selecting different appliances.
    author: wchen
    """
    def init(self):
        self.report = DnsTab()
        
    def config(self):
        self.tg.be.inputbox(ui_name=self.tg.be.el['gms_templates_dns']['inputbox ns_pri_dns'],axes='following-sibling').set(genIpAddr()[0])

    def test_dnsTabSelectingDifferentAppliances(self):
        self.reportSelAppliancesTemp(config_req=True)
