import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_passth_search
]
class TestTunnelsPassthSearch(VxoaTableSearchTemp,unittest.TestCase):
    """
    Verify the search function works well in the 'tunnels' page
    author: zzhou
    """
    def init(self):
        self.page = ConfTunnels(False)
        self.search_columns = [self.page.el['table pt_pt_tunnel']]
        
    def before(self):
        self.page.be.button(ui_name=self.page.el['button def_pt']).click(1)
        self.sp1 = ApMgmGlobals.getAppliance()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        local_ip = self.tb_para["SP1_APPIP"]
        self.alias_name = 'ptTunnelUi_%s' % (random.randint(1,40))
        self.cmd1 = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.sp1_sess = ApplianceSession(self.sp1)
        self.sp1_sess.execute("interface tunnel " + self.alias_name + " create " + local_ip + " "+ self.cmd1 +" 100 auto gre_ip")
        self.page.be.button(ui_name=self.page.el['button refresh']).click(3)

    def restore(self):
        self.sp1_sess.execute("no interface tunnel " + self.alias_name)
        self.sp1_sess.close()

    def test_tunnels_passth_search(self):
        self.vxoaTableSearchTemp()
