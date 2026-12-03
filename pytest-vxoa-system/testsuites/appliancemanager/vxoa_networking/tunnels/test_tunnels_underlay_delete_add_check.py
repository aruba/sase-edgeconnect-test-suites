import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_underlay_delete_add_check
]
class TestTunnelsUnderlayDeleteAddCheck(unittest.TestCase):
    """
    Delete underlay tunnel then add new one, check up status
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfTunnels()

    def test_tunnels_underlay_delete_add_check(self):
        app1 = ApMgmGlobals().getAppliance()
        app2 = ApMgmGlobals.getOtherAppliance()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.local_ip = self.tb_para["SP1_APPIP"]
        self.remote_ip = self.tb_para['SP2_APPIP']
        self.alias_name = genRandomChar(str_type = "alphabet",length=6)
        self.name = genRandomChar(str_type = "alphabet",length=6)
        self.step.genStep("into to appliance a and delete all")
        self.page.be.button(ui_name=self.page.el['button def_underlay']).click(3)
        self.page.del_tunnel()

        time.sleep(10)
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_alias'],section=self.el_section).set(self.alias_name)
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set(self.local_ip)
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_remote'],section=self.el_section,num=3).set(self.remote_ip)
        self.page.be.select(ui_name=self.page.el['select u_mode'],section=self.el_section).set(self.drive_data['un_mode'][1])
        
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(10)
        
        self.step.genStep("switch to appliance b and check the column")
        self.app1_win = Sel().getCurrentWindow()
        self.app2_win = Sel().openNewWindow()
        Sel().switchWindow(self.app2_win) 
        assert_true(Login(app2).login())
        self.page2 = ConfTunnels()
        self.page2.be.button(ui_name=self.page2.el['button def_underlay']).click(1)
        self.page2.del_tunnel()
        time.sleep(10)
        self.page2.be.button(ui_name=self.page2.el['button def_add_tunnel']).click(5)
        self.get_section=self.page2.be.icon(attr=self.page2.el['icon whole_page'],ignore_hidden=True).xpath
        self.page2.be.inputbox(ui_name=self.page2.el['inputbox u_alias'],section=self.get_section).set(self.name)
        self.page2.be.inputbox(ui_name=self.page2.el['inputbox u_local'],section=self.get_section,num=2).set(self.remote_ip)
        self.page2.be.inputbox(ui_name=self.page2.el['inputbox u_remote'],section=self.get_section,num=3).set(self.local_ip)
        self.page2.be.select(ui_name=self.page2.el['select u_mode'],section=self.get_section).set(self.drive_data['un_mode'][1])
        self.page2.be.button(ui_name=self.page2.el['button save'],section=self.get_section).click(5)
        time.sleep(50)
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)

        assert_equal([['up - active']],self.page2.tb.data(columns=self.page2.el['table a_status']))
        Sel().switchWindow(self.app1_win) 
        self.page.be.button(ui_name=self.page.el['button refresh']).click(1)
        assert_equal([['up - active']],self.page.tb.data(columns=self.page.el['table a_status']))
        
    def tearDown(self):
        try:
            resetTunnel()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
           
        
