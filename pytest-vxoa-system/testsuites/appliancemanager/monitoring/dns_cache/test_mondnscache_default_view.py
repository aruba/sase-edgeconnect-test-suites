import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.dnscache,
    pytest.mark.test_mondnscache_default_view
]
class TestMonDnsCacheDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    sel-1204:Verify the default view of "Countries" page.
    author: zzhou
    """
    def init(self):
        self.page = MonDnsCache()
        self.title_section = self.whole_section = self.page.be.icon(attr=self.page.el['icon whole_section']).xpath
        self.help_link = False
       
    def test_mondnscache_Default_View(self):
        self.vxoaDefaultViewTemp()
