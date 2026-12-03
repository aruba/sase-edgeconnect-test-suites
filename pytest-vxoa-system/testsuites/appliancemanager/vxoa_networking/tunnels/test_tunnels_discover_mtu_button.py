import pytest
from api.common.apmgm_dependency import *
from api.common.globals import GmsTestGlobals,ApMgmGlobals

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_discover_mtu_button
]
class TestTunnelsDiscoverMtuButton(unittest.TestCase):
    """
    Check rediscover MTU button if condition is changed
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfTunnels()

    def test_tunnels_discover_mtu_button(self):
        self.spa = ApMgmGlobals.getAppliance()
        self.spas = ApplianceSession(self.spa)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        local_ip = self.tb_para["SP1_APPIP"]
        self.remote_ip = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.alias_name = genRandomChar(str_type = "alphabet",length=6)
        self.page.be.button(ui_name=self.page.el['button def_underlay']).click(3)
        self.step.genStep("add a new underlay tunnel")
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_alias'],section=self.el_section).set(self.alias_name)
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set(local_ip)
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_remote'],section=self.el_section,num=3).set(self.remote_ip)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(5)
        
        self.page.be.inputbox(Ui_name=self.page.el['inputbox def_search'],section=self.page.tb.table, ignore_hidden=True).set(self.alias_name+'\ue007')
        self.page.tb.select(row=1,column=self.page.el['table a_name'],click=1)
        assert_true(self.page.be.button(ui_name=self.page.el['button def_rediscover_mtu']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button def_rediscover_mtu']).is_enabled())

        self.step.genStep("click edit, then modify the Auto Discover MTU Enabled as False")
        self.page.tb.select(row=1,column=self.page.el['table a_edit'],click=1)
        self.page.be.checkbox(ui_name=self.page.el['checkbox u_auto_discover'],section=self.el_section).set(False)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(10)
        self.page.be.inputbox(Ui_name=self.page.el['inputbox def_search'],section=self.page.tb.table, ignore_hidden=True).set(""+'\ue007')
        assert_false(self.page.be.button(ui_name=self.page.el['button def_rediscover_mtu']).is_enabled())
        
    def tearDown(self):
        try:
            self.step.genStep('Restore the tunnels.')
            self.page.be.inputbox(Ui_name=self.page.el['inputbox def_search'],section=self.page.tb.table, ignore_hidden=True).set(self.alias_name+'\ue007')
            self.page.be.icon(attr=self.page.el['icon close'], section=self.page.tb.table).click(1)
            self.page.be.button(ui_name=self.page.el['button del_dp_tun'],section=self.page.be.text(ui_name=self.page.el['text delete'])).click(5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        

