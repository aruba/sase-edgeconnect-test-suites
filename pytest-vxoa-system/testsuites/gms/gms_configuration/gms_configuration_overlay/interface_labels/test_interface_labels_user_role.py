import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.interface_labels,
    pytest.mark.test_InterfaceLabels_user_role
]
class TestinterfacelabelsUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Interface Labels page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.lb = InterfaceLabels()
        self.init_el = self.lb.be.el['initialization']
        self.common_el = self.lb.be.el['common_element']
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_interface_labels'])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open the '%s' setting page." % (self.lb.be.el['gms_user_management']['text role_net_mgmt'],self.menu.el['link tabs_interface_labels']))
            assert_true(self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).is_displayed())
            self.lb.be.button(ui_name=self.lb.el['button ui_close']).click(1)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.lb.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.lb.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.lb.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()

    def test_interfacelabelsUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.lb.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.lb.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
