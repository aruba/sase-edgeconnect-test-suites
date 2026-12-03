import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_underlay_refresh
]
class TestTunnelsUnderlayRefresh(VxoaTableRefreshTemp, unittest.TestCase):
    """
    Verify the Refresh function works well in the 'configuration-tunnel-underlay' page
    author: zzhou
    """
    def init(self):
        self.page = ConfTunnels()
        
    def test_tunnels_underlay_refresh(self):
        self.vxoaTableRefreshTemp()
        
    def before(self):
        self.page.be.button(ui_name=self.page.el['button def_underlay']).click(1)
        self.page.be.button(ui_name=self.page.el['button refresh'],ignore_hidden=True).click(1)
        self.page.waitProgressBarInvisiable()

    def clickrefresh(self):
        self.page.be.button(ui_name=self.page.el['button refresh'],ignore_hidden=True).click(1.5)
        self.page.waitProgressBarInvisiable()
        assert_equal(self.page.be.icon(attr=self.page.el['icon refresh_min_msg']).text, '')

    def postData(self):
        self.sp1 = ApMgmGlobals.getAppliance()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        local_ip = self.tb_para["SP1_APPIP"]
        self.alias_name = genRandomChar(str_type = "alphabet",length=6)
        self.cmd1 = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.sp1_sess = ApplianceSession(self.sp1)
        self.sp1_sess.execute("interface tunnel " + self.alias_name + " create " + local_ip + " " + self.cmd1 +" 32 auto udp")
        
    def getUIData(self):
        self.step.genStep('Get UI data.')
        self.page.be.button(ui_name=self.page.el['button refresh']).click(4)
        self.ui_rep = self.page.tb.data(columns=[self.page.el['table a_edit'],self.page.el['table a_uptime'],self.page.el['table a_alert_tunnel'],self.page.el['table a_mtu'],""],included=False)
        for i in range(0,len(self.ui_rep)):
            if 'up' in self.ui_rep[i][2]:
                self.ui_rep[i][2] = str(self.ui_rep[i][2])[0:2]
            elif 'down' in self.ui_rep[i][2]:
                self.ui_rep[i][2] = str(self.ui_rep[i][2])[0:4]
            else:
                pass
        
    def restore(self):
        self.sp1_sess.execute("no interface tunnel " + self.alias_name)
        self.sp1_sess.close()
        
    def getRest(self):
        self.tb_rst = self.page.parseTunnelsRest()
        
    def verifyRest(self):
        self.step.genStep('Verify the UI data is consistent with Rest API. VXOA UI data: %s, Rest data: %s.' % (self.ui_rep, self.tb_rst))
        assert_true(assertRecordsEqual(sorted(self.ui_rep),sorted(self.tb_rst)))
