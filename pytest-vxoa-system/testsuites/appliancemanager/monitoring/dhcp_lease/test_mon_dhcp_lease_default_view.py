import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.dhcp_lease,
    pytest.mark.test_mon_dhcp_lease_default_view
]
class TestMonDhcpLeaseDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    sel-1197:Verify the default view of 'DHCP Lease' page
    author: llei
    """
    def init(self):
        self.page = MonDhcpLease()
        self.title_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.help_section = self.title_section

    def test_monDhcpLeaseDefaultView(self):
        self.vxoaDefaultViewTemp()
