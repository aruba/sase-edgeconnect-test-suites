import pytest
from api.common.gms_dependency import *
import session
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.broadcastcli,
    pytest.mark.broadcastcliTC_03
]
class TestBroadcastCliSelectAppliance(unittest.TestCase):
    """
    Verify Broadcast Cli commands are sent only to the selected appliance
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.sps = GmsTestGlobals.getTestbed().SPs()
        self.cli_cmd = self.drive_data["cli_commands"]
    
    def test_broadcastCliSelectAppliance(self):
        tree = DynaTree()
        menu = Menu()
        cli = BroadcastCli()
        apps = tree.getAppIPName()
        expect_result = {}
        
        for app in apps:
            app_node = app[0] + " (" + app[1] + ")"
            self.step.genStep("Select appliance %s in the tree" % app_node)
            tree.select(app_node)
            self.step.genStep("Click 'Broadcast CLI' link in Maintenance menu")
            menu.open(cli.menu_nav[0],cli.menu_nav[1])
            self.step.genStep("Send Broadcast Cli command")
            cli.sendCmd(self.cli_cmd)
            cli.clickButton(self.drive_data["cli_buttons"][0])
            cli.waitingResults()
            self.step.genStep("Get Broadcast Cli ouput from Web UI")
            actual_result = cli.output()
            cli.clickButton(self.drive_data["cli_buttons"][2])
            
            for sp in self.sps:
                if sp['mgmt_addr'] == app[0]:
                    self.step.genStep("Send Cli Command on %s" % app[0])
                    spsession = ApplianceSession(sp)
                    self.step.genStep("Get Cli ouput from Appliance")
                    cmd_result = []
                    for cmd in self.cli_cmd:
                        raw_output = spsession.execute(cmd)
                        rows = raw_output.split("\r\n")[1:]
                        rows = [_f for _f in rows if _f]
                        cmd_result.append([cmd, rows])
                    spsession.close()
                    expect_result[app_node] = cmd_result
                    self.step.genInfo("Actual result: %s. Expect result: %s." % (actual_result, expect_result))
                    assert_equal(expect_result, actual_result)
        no_app_result = copy.deepcopy(expect_result)
        for app in apps:
            app_node = app[0] + " (" + app[1] + ")"
            self.step.genStep("Deselect appliance %s in the tree" % app_node)
            tree.disselect(app_node)
            self.step.genStep("Click 'Broadcast CLI' link in Maintenance menu")
            menu.open(cli.menu_nav[0],cli.menu_nav[1])
            self.step.genStep("Send Broadcast Cli command")
            cli.sendCmd(self.cli_cmd)
            cli.clickButton(self.drive_data["cli_buttons"][0])
            cli.waitingResults()
            self.step.genStep("Get Broadcast Cli ouput from Web UI")
            actual_result = cli.output()
            cli.clickButton(self.drive_data["cli_buttons"][2])
            expect_result.pop(app_node)
            if expect_result == {}:
                expect_result = no_app_result
            self.step.genInfo("Actual result: %s. Expect result: %s." % (actual_result, expect_result))
            assert_equal(expect_result, actual_result)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
