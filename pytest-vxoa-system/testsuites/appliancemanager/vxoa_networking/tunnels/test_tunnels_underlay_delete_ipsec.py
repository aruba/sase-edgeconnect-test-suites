import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_underlay_delete_ipsec
]
class TestTunnelsDeleteIpsec(unittest.TestCase):
    """
    Delete tunnels with Ipsec mode
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfTunnels()
        
    def test_tunnels_underlay_delete_ipsec(self):
        self.sp1 = ApMgmGlobals.getAppliance()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        local_ip = self.tb_para["SP1_APPIP"]
        self.remote_ip = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.alias_name = genRandomChar(str_type = "alphabet",length=6)
        max_num = random.randint(1,4000)
        pass_key = genRandomChar(str_type = "alphabet",length=8)
        original_data = self.page.tb.data(columns=[self.page.el['table a_edit'],self.page.el['table a_uptime'],self.page.el['table a_alert_tunnel'],self.page.el['table a_mtu'],""],included=False)
        for i in range(0,len(original_data)):
            if 'up' in original_data[i][2]:
                original_data[i][2] = str(original_data[i][2])[0:2]
            elif 'down' in original_data[i][2]:
                original_data[i][2] = str(original_data[i][2])[0:4]
            else:
                pass
        self.page.be.button(ui_name=self.page.el['button def_underlay']).click(3)
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_alias'],section=self.el_section).set(self.alias_name)
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set(local_ip)
        self.page.be.select(ui_name=self.page.el['select u_mode'],section=self.el_section).set(self.drive_data['un_mode'][2])
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_remote'],section=self.el_section,num=3).set(self.remote_ip)
        self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox i_key'],section=self.el_section).set(pass_key)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(5)
        self.step.genStep('Get UI data.')
        self.page.be.button(ui_name=self.page.el['button refresh']).click(1)
        self.ui_rep = self.page.tb.data(columns=[self.page.el['table a_edit'],self.page.el['table a_uptime'],self.page.el['table a_alert_tunnel'],self.page.el['table a_mtu'],""],included=False)
        for i in range(0,len(self.ui_rep)):
            if 'up' in self.ui_rep[i][2]:
                self.ui_rep[i][2] = str(self.ui_rep[i][2])[0:2]
            elif 'down' in self.ui_rep[i][2]:
                self.ui_rep[i][2] = str(self.ui_rep[i][2])[0:4]
            else:
                pass
        self.tb_rst = self.page.parseTunnelsRest()
        self.step.genStep('Verify the UI data is consistent with Rest API. VXOA UI data: %s, Rest data: %s.' % (self.ui_rep, self.tb_rst))
        assert_true(assertRecordsEqual(sorted(self.ui_rep),sorted(self.tb_rst)))
        
        self.page.be.inputbox(Ui_name=self.page.el['inputbox def_search'],section=self.page.tb.table, ignore_hidden=True).set(self.alias_name+'\ue007')
        self.page.be.icon(attr=self.page.el['icon close'], section=self.page.tb.table).click(1)
        self.page.be.button(ui_name=self.page.el['button del_dp_tun'],section=self.page.be.text(ui_name=self.page.el['text delete'])).click(5)
        self.page.be.inputbox(Ui_name=self.page.el['inputbox def_search'],section=self.page.tb.table, ignore_hidden=True).set(""+'\ue007')

        self.step.genStep('Get UI data.')
        self.del_rep = self.page.tb.data(columns=[self.page.el['table a_edit'],self.page.el['table a_uptime'],self.page.el['table a_alert_tunnel'],self.page.el['table a_mtu'],""],included=False)
        for i in range(0,len(self.del_rep)):
            if 'up' in self.del_rep[i][2]:
                self.del_rep[i][2] = str(self.del_rep[i][2])[0:2]
            elif 'down' in self.del_rep[i][2]:
                self.del_rep[i][2] = str(self.del_rep[i][2])[0:4]
            else:
                pass
        self.del_rst = self.page.parseTunnelsRest()
        assert_true(assertRecordsEqual(self.del_rep,original_data))
        self.step.genStep('Verify the UI data is consistent with Rest API. VXOA UI data: %s, Rest data: %s.' % (self.del_rep, self.del_rst))
        assert_true(assertRecordsEqual(sorted(self.del_rep),sorted(self.del_rst)))
        
    def tearDown(self):
        try:
            self.step.genStep('Restore the tunnels.')
            resetTunnel()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
