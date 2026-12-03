import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.common_tg,
    pytest.mark.test_template_group_user_role,
    pytest.mark.userrole
]
class TestTempGroupUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Templates
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.tg = TemplateGroups()
    
    def __verify(self, user):
        assert_true(Login().login(user,user))
        self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        if user == self.tg.be.el['initialization']['text mgmt_user']:
            self.step.genStep("Verify that the new group(%s) is in the 'Template Group' list." % self.groupname)
            assert_true(self.groupname in self.tg.be.select(section=self.tg.be.icon(attr=self.tg.el['icon temp_control_panel']).xpath).options)
        else:
            assert_true(self.tg.be.text(ui_name=self.tg.be.el['common_element']['text no_permission']).is_displayed())
            assert_false(self.groupname in self.tg.be.select(section=self.tg.be.icon(attr=self.tg.el['icon temp_control_panel']).xpath).options)
            Logout().logout()
            
    def test_tempGroupUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.tg.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.tg.be.el['initialization']['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.tg.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.tg.be.el['initialization']['text mgmt_user'])
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
