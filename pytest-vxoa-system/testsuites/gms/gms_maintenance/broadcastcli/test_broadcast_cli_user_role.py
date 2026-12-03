import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.broadcastcli,
    pytest.mark.test_broadcast_cli_user_role,
    pytest.mark.userrole
]
class TestBroadcastCliUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Broadcast CLI
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.menu = Menu()
        self.cli = BroadcastCli()
        self.el = self.cli.be.el['gms_broadcast_cli']
        self.init_el = self.cli.be.el['initialization']
        self.common_el = self.cli.be.el['common_element']
        self.tree = DynaTree()
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.tree.select(self.cli.be.el['gms_tree']['link tree_root'])
        time.sleep(1)
        self.menu.open(self.menu.el['link administration'],self.menu.el['link mtn_broadcast_cli'])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can send command to appliances." % self.cli.be.el['gms_user_management']['text role_net_mgmt'])
            empty_result = self.cli.output()
            self.cli.sendCmd(self.drive_data["cli_commands"])
            self.cli.be.button(ui_name=self.el['button send_cmd']).click(1)
            self.cli.waitingResults()
            actual_result = self.cli.output()
            self.cli.be.button(ui_name=self.el['button close']).click(1)
            self.step.genInfo("Actual result: %s." % actual_result)
            assert_true(empty_result != actual_result)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.cli.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.cli.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.cli.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_broadcastCliUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.cli.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.cli.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
