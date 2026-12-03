import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.nexthop,
    pytest.mark.test_nexthop_default_view
]
class TestNextHopDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Monitoring - Next-hop Reachability page
    author: rwei
    """
    def init(self):
        self.page = NextHop()
        self.help_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
    
    def test_NextHopDefaultView(self):
        self.vxoaDefaultViewTemp()
