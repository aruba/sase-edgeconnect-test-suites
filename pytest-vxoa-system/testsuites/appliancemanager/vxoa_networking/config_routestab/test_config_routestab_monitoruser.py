import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_monitoruser,
    pytest.mark.monitoruser
]

class TestConfigRoutesMonitorUser(VxoaMonitorUserTemp,unittest.TestCase):
    """
    Verify monitor user can not do any operation in Configuration-routes tab page
    author: zzhou
    """
    def init(self):
        self.page = ConfRoutesTab()

    def config(self):
        asn = random.randint(1,100)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set(asn)
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(1)
        self.cmd1 = "%s.%s.%s.0/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        self.mgmt_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(self.mgmt_nexthop)
        self.page.be.button(ui_name=self.page.el['button p_add'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)
        
    def verify(self):
        results = self.page.parseRoutesTbRest(applianceGet(RestURL.SUBNETS3_ALL))
        assert_true(self.cmd1 not in results)

    def test_ConfigRoutestabMonitorUser(self):
        self.vxoaMonitorUserTemp()


        
