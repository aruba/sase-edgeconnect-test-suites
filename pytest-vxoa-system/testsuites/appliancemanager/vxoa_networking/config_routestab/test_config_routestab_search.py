import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_search
]
class TestConfigRoutesTabSearch(VxoaTableSearchTemp,unittest.TestCase):
    """
    Verify the search function works well in the 'routes' page
    author: zzhou
    """
    def init(self):
        self.page = ConfRoutesTab()
        self.search_columns = [self.page.el['table subnet']]
        
    def before(self):
        self.sp1 = ApMgmGlobals.getAppliance()
        self.cmd1 = "subnet %s.%s.%s.0/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        self.mgmt_nexthop = "nexthop %s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.sp1_sess = ApplianceSession(self.sp1)
        self.sp1_sess.execute(self.cmd1 + " " + self.mgmt_nexthop)
        
    def restore(self):
        self.sp1_sess.execute('no'+" "+ self.cmd1 + " " + self.mgmt_nexthop)
        self.sp1_sess.close()
    
    def test_ConfigroutesTabSearch(self):
        self.vxoaTableSearchTemp()
