import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_manage_appliance_user_role,
    pytest.mark.userrole
]
class TestTunnelGroupstabManageApplianceUserRole(unittest.TestCase):
    """
    Verify user role works properly --Tunnel Groups page -->turn to manage appliance and tunnel group page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu() 
        self.report = TunnelgroupsTab()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.page = TunnelgroupsTab(False)
        self.init_el = self.page.be.el['initialization']
        self.common_el = self.page.be.el['common_element']
        self.login = Login()
        self.app = ApMgmGlobals.getAppliance()
        self.name = genRandomChar('alphabet', 8)

    def __verify(self, user):
        assert_true(self.login.login(user,user))
        time.sleep(3)
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_tunnel_groups'])
        self.report.be.link(ui_name=self.report.el['link def_manage_app'],section=self.el_section).click(1)
        self.tree = DynaTree()  
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app['name'].upper()))
        if user == self.init_el['text mgmt_user']:
            self.page.be.checkbox(ui_name=self.name,section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel'],ignore_hidden=True).xpath).set(True)
            assert_true(self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).is_enabled())
            self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).click(1)
            self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon apply_dialog'],ignore_hidden=True).xpath).click(1)
            assert_true(self.page.be.text(ui_name=self.page.el['text app_ch']).is_displayed())
            self.page.be.checkbox(ui_name=self.name,section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel'],ignore_hidden=True).xpath,num=2).set(True)
            self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).click(1)
            self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon apply_dialog'],ignore_hidden=True).xpath).click(1)
            self.page.be.link(ui_name=self.page.el['link def_edit_tunnel'],section=self.page.be.icon(attr=self.page.el['icon whole_manage'],ignore_hidden=True).xpath).click(1)
            self.report.be.link(ui_name=self.report.el['link def_delete'],section=self.el_section).click(1)
            self.report.be.button(ui_name=self.report.el['button delete'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        else:
            self.page.be.checkbox(ui_name=self.name,section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel'],ignore_hidden=True).xpath).set(True)
            assert_true(self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).is_enabled())
            self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).click(1)
            self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon apply_dialog'],ignore_hidden = True).xpath).click(1)
            assert_true(self.page.be.text(ui_name=self.common_el['text no_permission']).is_displayed())
            self.page.be.icon(attr=self.page.be.el['common_element']['icon msg_close']).click(1)
            Logout().logout()

    def test_TunnelGroupstabManageApplianceUserRole(self):
        
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden = True).xpath
        self.report.be.link(ui_name=self.report.el['link def_add_name'],section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
        self.report.be.button(ui_name=self.report.el['button add'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text suc_add_data']).is_displayed())
        Logout().logout()
        
        self.step.genStep("Login GMS via '%s' user." % self.page.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.page.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
