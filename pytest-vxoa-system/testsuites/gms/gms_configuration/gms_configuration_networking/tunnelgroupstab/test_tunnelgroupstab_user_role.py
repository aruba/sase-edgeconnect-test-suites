import pytest
    
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_user_role,
    pytest.mark.userrole
]
class TestTunnelGroupstabUserRole(unittest.TestCase):
    """
    Verify user role works properly --Tunnel Groups page 
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.page = TunnelgroupsTab()
        self.init_el = self.page.be.el['initialization']
        self.common_el = self.page.be.el['common_element']
        self.login = Login()

    def __verify(self, user):
        assert_true(self.login.login(user,user))
        time.sleep(3)
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_tunnel_groups'])
        self.el_section = self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden = True).xpath
        self.name = genRandomChar('alphabet', 8)
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open the setting page." % self.page.be.el['gms_user_management']['text role_net_mgmt'])
            self.page.be.text(ui_name=self.page.el['text title'],section=self.el_section).is_displayed()
            self.page.be.link(ui_name=self.page.el['link def_add_name'],section=self.el_section).click(1)
            self.page.be.inputbox(ui_name=self.page.el['inputbox tunnel_name'],section=self.page.be.icon(attr=self.page.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
            self.page.be.button(ui_name=self.page.el['button add'],section=self.page.be.icon(attr=self.page.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
            assert_true(self.page.be.text(ui_name=self.page.el['text suc_add_data']).is_displayed())
            self.page.be.link(ui_name=self.page.el['link def_delete'],section=self.el_section).click(1)
            self.page.be.button(ui_name=self.page.el['button delete'],section=self.page.be.icon(attr=self.page.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not add the new tunnel group." % self.page.be.el['gms_user_management']['text role_net_mon'])
            self.page.be.link(ui_name=self.page.el['link def_add_name'],section=self.el_section).click(1)
            self.page.be.inputbox(ui_name=self.page.el['inputbox tunnel_name'],section=self.page.be.icon(attr=self.page.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
            self.page.be.button(ui_name=self.page.el['button add'],section=self.page.be.icon(attr=self.page.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
            assert_true(self.page.be.text(ui_name=self.common_el['text no_permission']).is_displayed())
            self.page.be.icon(attr=self.page.be.el['common_element']['icon msg_close']).click(1)
            Logout().logout()
    
    def test_TunnelGroupstabUserRole(self):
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
