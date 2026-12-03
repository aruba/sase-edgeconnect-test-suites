import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.mon_tunnels,
    pytest.mark.test_mon_tunnels_search
]
class TestMonTunnelsSearch(VxoaTableSearchTemp, unittest.TestCase):
    """
    sel-650:Verify the 'Search' function in the table
    author: tjiaen
    """
    def init(self):
        self.page = MonTunnels()
        
    def before(self):
        self.cf_tunnel = ConfTunnels()
        self.step.genStep("Add a new entry in configuration")
        sps = GmsTestGlobals().getTestbed().SPs()
        spsessions = [ApplianceSession(x) for x in sps]
        resetTunnel(spsessions, sps)
        self.page.menu.select()
        list(map(lambda x: x.close(), spsessions))
    
    def test_monTunnelsSearch(self):
        self.vxoaTableSearchTemp()
