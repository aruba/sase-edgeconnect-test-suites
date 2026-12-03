import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.apprebootshutdown,
    pytest.mark.test_apprebootshutdown_user_role,
    pytest.mark.userrole
]
class TestAppRebootShutdownUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Reboot/Shutdown
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.menu = Menu()
        self.rs = RebootShutdown()
        self.el = self.rs.be.el['gms_reboot_shutdown_dialog']
        self.init_el = self.rs.be.el['initialization']
        self.common_el = self.rs.be.el['common_element']
        self.app = ApMgmGlobals.getAppliance()
        self.test_app = "%s (%s)" % (self.app["mgmt_addr"],self.app["name"].upper())
        self.spsession = ApplianceSession(self.app)
        self.tree = DynaTree()
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.tree.select(self.test_app)
        time.sleep(1)
        self.menu.open(self.rs.menu_nav[0], self.rs.menu_nav[1])
        self.step.genStep("Verify that the '%s' user can reboot appliance." % self.rs.be.el['gms_user_management']['text role_net_mgmt'])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify appliance is rebooted and wait for app coming up")
            self.rs.be.radiobutton(num=1, section=self.el['text def_operation']).set()
            self.rs.be.button(ui_name=self.el['button def_reboot_now']).click()
            self.rs.be.button(ui_name=self.el['button def_reboot_now'],section=self.el['section confirm_dialog']).click(2)
            assert_true(session.waitForAppliancesToReboot([self.spsession]))
            time.sleep(90)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.rs.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.rs.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.rs.be.button(ui_name=self.el['button close']).click(1)
            Logout().logout()
            
    def test_ApprebootShutdownUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.rs.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.rs.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            if not self.spsession.reachable():
                session.waitForAppliancesToReboot([self.spsession])
                time.sleep(60)
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
