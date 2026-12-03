import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_refresh
]
class TestConfigRoutesTabRefresh(VxoaTableRefreshTemp, unittest.TestCase):
    """
    Verify the Refresh function works well in the 'configuration-route' page
    author: zzhou
    """
    def init(self):
        self.page = ConfRoutesTab()
        
    def test_ConfigRoutesTabRefresh(self):
        self.vxoaTableRefreshTemp()

    def postData(self):
        self.sp1 = ApMgmGlobals.getAppliance()
        self.cmd1 = "subnet %s.%s.%s.0/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        self.mgmt_nexthop = "nexthop %s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.sp1_sess = ApplianceSession(self.sp1)
        self.sp1_sess.execute(self.cmd1 + " " + self.mgmt_nexthop)
        
    def getUIData(self):
        self.step.genStep('Get UI data.')
        self.ui_rep = self.page.tb.data(columns=[self.page.el['table edit'],self.page.el['table type'],self.page.el['table metric'],""],included=False)
    
    def restore(self):
        self.sp1_sess.execute('no'+" "+ self.cmd1 + " " + self.mgmt_nexthop)
        self.sp1_sess.close()
    
    def getRest(self):
        self.tb_rst = self.page.parseRoutesTbRest(applianceGet(RestURL.SUBNETS3_ALL))
