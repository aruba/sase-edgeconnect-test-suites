import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_underlay_add_same_tunnel
]
class TestTunnelsUnderlayAddSameTunnel(unittest.TestCase):
    """
    Add same tunnel and check if it display the wrong message
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfTunnels()

    def test_tunnels_underlay_add_same_tunnel(self):
        self.step.genStep("write a new tunnel")
        self.sp1 = ApMgmGlobals.getAppliance()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        local_ip = self.tb_para["SP1_APPIP"]
        self.remote_ip = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.again_ip = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.alias_name = genRandomChar(str_type = "alphabet",length=6)
        self.page.be.button(ui_name=self.page.el['button def_underlay']).click(3)
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_alias'],section=self.el_section).set(self.alias_name)
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set(local_ip)
        self.page.be.select(ui_name=self.page.el['select u_mode'],section=self.el_section).set(self.drive_data['un_mode'][0])
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_remote'],section=self.el_section,num=3).set(self.remote_ip)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(5)
        
        self.step.genStep("run the same steps again with same tunnel name to verify")
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_alias'],section=self.el_section).set(self.alias_name)
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set(local_ip)
        self.page.be.select(ui_name=self.page.el['select u_mode'],section=self.el_section).set(self.drive_data['un_mode'][0])
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_remote'],section=self.el_section,num=3).set(self.again_ip)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.icon(attr=self.page.el['icon global_msg'],ignore_hidden=True).is_displayed())
        
        self.page.be.icon(attr=self.page.el['icon msg_close_id'],ignore_hidden=True).click(1)
        self.page.be.button(ui_name=self.page.el['button cancel'],section=self.el_section).click(1)
        
        self.step.genStep("run the same steps again with same defination ip to verify")
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_alias'],section=self.el_section).set(self.alias_name)
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set(local_ip)
        self.page.be.select(ui_name=self.page.el['select u_mode'],section=self.el_section).set(self.drive_data['un_mode'][0])
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_remote'],section=self.el_section,num=3).set(self.remote_ip)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.icon(attr=self.page.el['icon global_msg'],ignore_hidden=True).is_displayed())
        
        self.page.be.icon(attr=self.page.el['icon msg_close_id'],ignore_hidden=True).click(1)
        self.page.be.button(ui_name=self.page.el['button cancel'],section=self.el_section).click(1)
        
    def tearDown(self):
        try:
            self.step.genStep('Restore the tunnels.')
            resetTunnel()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
