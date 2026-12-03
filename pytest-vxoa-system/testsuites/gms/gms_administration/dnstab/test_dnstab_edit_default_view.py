import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.dnstab,
    pytest.mark.test_dnstab_edit_default_view
]
class TestDnsTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "DNS"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = DnsTab()
        self.report.vel = self.report.be.el['vxoa_admin_dns']
        self.exp_btn_status = {self.report.vel['button def_add']:True}
        
    def test_DnsTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
