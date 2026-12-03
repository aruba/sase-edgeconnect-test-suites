import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.dnstab,
    pytest.mark.test_dnstab_edit_cancel
]
class TestDnsTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in DNS tab works well.
    author: yizhang
    """
    def init(self):
        self.report = DnsTab()
        self.report.vel = self.report.be.el['vxoa_admin_dns']
    
    def extra(self):
        self.primary = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_ns_pri_dns'], section=self.edit_section)
        self.secondary = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_ns_sec_dns'], section=self.edit_section)
        self.tertiary = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_ns_ter_dns'], section=self.edit_section)
        self.add = self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.edit_section)
        self.report.vtb = self.report.tb(table=self.edit_section)
        
    def config(self):
        self.primary.set(genIpAddr()[0])
        self.secondary.set(genIpAddr()[0])
        self.tertiary.set(genIpAddr()[0])
        self.add.click()
        self.report.vtb.set(value=[genRandomChar('alphabet', 8)])
        
    def getSettings(self):
        settings = []
        settings.append(self.primary.value)
        settings.append(self.secondary.value)
        settings.append(self.tertiary.value)
        settings.append(sorted(self.report.vtb.data()))
        return settings
    
    def test_DnsTabEditCancel(self):
        self.gmsEditCancelTemp()
