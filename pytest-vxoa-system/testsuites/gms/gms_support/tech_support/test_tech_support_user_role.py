import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_user_role,
    pytest.mark.userrole
]
class TestTechSupportUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Tech Support
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.menu = Menu()
        self.tabnav = TabNav()
        self.ts = TechSupport()
        self.el = self.ts.be.el['gms_tech_support']
        self.init_el = self.ts.be.el['initialization']
        self.common_el = self.ts.be.el['common_element']
        self.app = ApMgmGlobals.getAppliance()
        self.test_app = "%s (%s)" % (self.app["mgmt_addr"],self.app["name"].upper())
        self.tree = DynaTree()
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.tree.select(self.test_app)
        time.sleep(1)
        self.menu.open(self.ts.menu_nav[0],self.ts.menu_nav[1])
        self.ts.be.link(ui_name=self.el['link advanced']).click(1)
        self.ts.be.link(ui_name=self.el['link ext_generate_show_tech']).click(3)
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can stop settings" % self.ts.be.el['gms_user_management']['text role_net_mgmt'])
            assert_true(self.ts.be.icon(attr=self.el['icon show']).is_displayed())
            self.ts.be.button(ui_name=self.el['button cancel'],section=self.ts.be.icon(attr=self.el['icon bar']).xpath).click(10)
        else:
            self.step.genStep("Verify that the '%s' user can not save settings." % self.ts.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.ts.be.text(ui_name=self.common_el['text no_permission']).is_displayed())
            Logout().logout()
            
    def test_techSupportUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.ts.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.ts.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
