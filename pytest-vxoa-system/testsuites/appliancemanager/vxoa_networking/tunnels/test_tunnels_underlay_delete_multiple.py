import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_underlay_delete_multiple
]
class TestTunnelsUnderlayDeleteMultiple(unittest.TestCase):
    """
    Delete tunnels using multi-select (selecting multiple tunnels)
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfTunnels()
        
    def test_tunnels_underlay_delete_multiple(self):
        self.sp1 = ApMgmGlobals.getAppliance()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        local_ip = self.tb_para["SP1_APPIP"]
        self.remote_ip = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.sec_ip = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.alias_name = genRandomChar(str_type = "alphabet",length=6)
        self.modify_name = genRandomChar(str_type = "alphabet",length=6)
        max_num = random.randint(1,4000)
        pass_key = genRandomChar(str_type = "alphabet",length=8)
        self.page.be.button(ui_name=self.page.el['button def_underlay']).click(3)
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_alias'],section=self.el_section).set(self.alias_name)
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set(local_ip)
        self.page.be.select(ui_name=self.page.el['select u_mode'],section=self.el_section).set(self.drive_data['un_mode'][0])
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_remote'],section=self.el_section,num=3).set(self.remote_ip)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(5)

        self.step.genStep("add second new one")
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_alias'],section=self.el_section).set(self.modify_name)
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set(local_ip)
        self.page.be.select(ui_name=self.page.el['select u_mode'],section=self.el_section).set(self.drive_data['un_mode'][2])
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_remote'],section=self.el_section,num=3).set(self.sec_ip)
        self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox i_key'],section=self.el_section).set(pass_key)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(5)
        
        self.step.genStep("use crtl + shift then delete the new added tunnels")
        self.page.tb.select(row=[self.alias_name,self.modify_name],column=self.page.el['table a_name'],click=1)
        self.page.be.icon(attr=self.page.el['icon close'], section=self.page.tb.select(row=self.alias_name,click=None)['xpath'], comment='Delete Icon').click(5)
        get_icon = self.page.be.icon(attr=self.page.el['icon whole_delete']).text
        assert_true(self.alias_name in get_icon)
        assert_true(self.modify_name in get_icon)
        self.page.be.button(ui_name=self.page.el['button del_dp_tun'],section=self.page.be.text(ui_name=self.page.el['text delete'])).click(5)
        
        tb_data = self.page.tb.data(columns=self.page.el['table a_name'])
        assert_true(self.alias_name not in tb_data)
        assert_true(self.modify_name not in tb_data)
        
    def tearDown(self):
        try:
            self.step.genStep('Restore the tunnels.')
            resetTunnel()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
