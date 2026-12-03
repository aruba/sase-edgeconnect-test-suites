import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_passth_edit_ipsec
]
class TestTunnelsPassthEditIpsec(unittest.TestCase):
    """
    Check the ipsec mode work well after click edit and modify
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfTunnels(False)
        
    def test_tunnels_passth_edit_ipsec(self):
        self.sp1 = ApMgmGlobals.getAppliance()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        local_ip = self.tb_para["SP1_APPIP"]
        self.remote_ip = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.alias_name = genRandomChar(str_type = "alphabet",length=6)
        self.modify_name = genRandomChar(str_type = "alphabet",length=6)
        max_num = random.randint(1,4000)
        pass_key = genRandomChar(str_type = "alphabet",length=9)
        self.step.genStep("add a new pt tunnel")
        self.page.be.button(ui_name=self.page.el['button def_pt']).click(3)
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath
        self.page.be.inputbox(ui_name=self.page.el['inputbox g_alias'],section=self.el_section).set(self.alias_name)
        self.page.be.inputbox(ui_name=self.page.el['inputbox g_local'],section=self.el_section,num=2).set(local_ip)
        self.page.be.inputbox(ui_name=self.page.el['inputbox g_remote'],section=self.el_section,num=3).set(self.remote_ip)
        self.page.be.select(ui_name=self.page.el['select g_mode'],section=self.el_section).set(self.drive_data['pt_mode'][2])
        self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox i_key'],section=self.el_section).set(pass_key)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(5)
        
        self.step.genStep("modify it and check the uneditable elements")
        self.page.be.inputbox(Ui_name=self.page.el['inputbox def_search'],section=self.page.tb.table, ignore_hidden=True).set(self.alias_name+'\ue007')
        self.page.tb.select(row=1, column=self.page.el['table pt_edit'], click=10)
        self.page.be.inputbox(ui_name=self.page.el['inputbox g_alias'],section=self.el_section).set(self.modify_name)
        self.page.be.select(ui_name=self.page.el['select g_admin'],section=self.el_section,num=2).set(self.drive_data['admin'][1])
        self.page.be.select(ui_name=self.page.el['select g_nat'],section=self.el_section,num=3).set(self.drive_data['nat'][1])
        self.page.be.checkbox(ui_name=self.page.el['checkbox g_auto_max'],section=self.el_section).set(False)
        self.page.be.inputbox(ui_name=self.page.el['inputbox g_max'],section=self.el_section,num=5).set(max_num)
        
        assert_false(self.page.be.select(ui_name=self.page.el['select g_mode'],section=self.el_section).is_enabled())
        assert_false(self.page.be.inputbox(ui_name=self.page.el['inputbox g_local'],section=self.el_section,num=2).is_enabled())
        assert_false(self.page.be.inputbox(ui_name=self.page.el['inputbox g_remote'],section=self.el_section,num=3).is_enabled())
        assert_false(self.page.be.inputbox(ui_name=self.page.el['inputbox g_peer'],section=self.el_section,num=4).is_enabled())
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(5)
        self.page.be.text(ui_name=self.page.el['text error_snat'],section=self.el_section).is_displayed()
        
        self.page.be.select(ui_name=self.page.el['select g_nat'],section=self.el_section,num=3).set(self.drive_data['nat'][0])
        self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox i_key'],section=self.el_section).set(pass_key)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(5)

        self.page.be.inputbox(Ui_name=self.page.el['inputbox def_search'],section=self.page.tb.table, ignore_hidden=True).set(""+'\ue007')
        self.step.genStep('Get UI data.')
        self.page.be.button(ui_name=self.page.el['button refresh']).click(4)
        self.ui_rep = self.page.tb.data(columns=[self.page.el['table pt_edit'],""],included=False)
        for i in range(0,len(self.ui_rep)):
            if 'up' in self.ui_rep[i][2]:
                self.ui_rep[i][2] = str(self.ui_rep[i][2])[0:2]
            elif 'down' in self.ui_rep[i][2]:
                self.ui_rep[i][2] = str(self.ui_rep[i][2])[0:4]
            else:
                pass
        self.tb_rst = self.page.parsePtTunnels()
        self.step.genStep('Verify the UI data is consistent with Rest API. VXOA UI data: %s, Rest data: %s.' % (self.ui_rep, self.tb_rst))
        assert_true(assertRecordsEqual(sorted(self.ui_rep),sorted(self.tb_rst)))
        
    def tearDown(self):
        try:
            self.step.genStep('Restore the tunnels.')
            self.page.be.inputbox(Ui_name=self.page.el['inputbox def_search'],section=self.page.tb.table, ignore_hidden=True).set(self.modify_name+'\ue007')
            self.page.be.icon(attr=self.page.el['icon close'], section=self.page.tb.table).click(1)
            self.page.be.button(ui_name=self.page.el['button del_dp_tun'],section=self.page.be.text(ui_name=self.page.el['text delete'])).click(5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
        
