import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.broadcastcli,
    pytest.mark.test_broadcast_cli_send_button_status
]
class TestBroadcastCliSendButtonStatus(unittest.TestCase):
    """
    Verify the status of 'Send Commands' and 'Cancel' buttons when we send CLI commands using Broadcast CLI.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        tree = DynaTree()
        appname = tree.getAppliances()
        tree.select(appname[0])
        menu = Menu()
        menu.open(menu.el['link administration'],menu.el['link mtn_broadcast_cli'])

    def test_broadcastCliSendButtonStatus(self):
        cli = BroadcastCli()
        self.step.genStep("Send some commands to the CLI area.")
        cli.sendCmd(self.drive_data["cli_commands"])
        cli.be.button(ui_name=cli.el['button send_cmd']).click()
        
        self.step.genStep("Verify the status of 'Send Commands' and 'Cancel' buttons when sending CLI commands.")
        assert_false(cli.be.button(ui_name=cli.el['button send_cmd']).is_enabled())
        assert_true(cli.be.button(ui_name=cli.el['button cancel']).is_enabled())
        
        time.sleep(10)
        self.step.genStep("Verify the status of 'Send Commands' and 'Cancel' buttons after output is returned.")
        btns_stat_returned = cli.chkButtonStat()
        assert_true(cli.be.button(ui_name=cli.el['button send_cmd']).is_enabled())
        assert_false(cli.be.button(ui_name=cli.el['button cancel']).is_enabled())
        
        cli.be.button(ui_name=cli.el['button close']).click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
