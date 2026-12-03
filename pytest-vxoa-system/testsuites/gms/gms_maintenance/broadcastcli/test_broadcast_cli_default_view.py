import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.broadcastcli,
    pytest.mark.test_broadcast_cli_default_view,
    pytest.mark.sanity_test
]
class TestBroadcastCliDefaultView(unittest.TestCase):
    """
    Verify the default view of the Broadcast Cli.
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

    def test_broadcastCliDefaultView(self):
        cli = BroadcastCli()
        self.step.genStep("Verify the title of 'Broadcast CLI' dialog is '%s'." % cli.el['text title'])
        assert_equal(cli.el['text title'], cli.be.icon(attr=cli.be.el['common_element']['icon dialog_title'],attr_partial=False,ignore_hidden=True,comment='Title').text)
        
        self.step.genStep("Verify the buttons status in 'Broadcast CLI' dialog is correct.")
        for val in list(cli.be.dict_filter(cli.el,'button').values()):
            self.step.genInfo("Verify the button '%s' is displayed." % val)
            assert_true(cli.be.button(ui_name=val).is_displayed())
            if val == cli.el['button cancel']:
                self.step.genInfo("Verify the button '%s' is disabled." % val)
                assert_false(cli.be.button(ui_name=val).is_enabled())
            else:
                self.step.genInfo("Verify the button '%s' is enabled." % val)
                assert_true(cli.be.button(ui_name=val).is_enabled())
        
        self.step.genStep("Verify the defalut commands in 'Broadcast CLI' dialog is correct.")
        default_cmd = cli.getDefaultCmd()
        for i in range(0,len(default_cmd)):
            assert_true(assertRecordsEqual(self.drive_data["default_cmd"][i], default_cmd[i]))
        
        cli.be.button(ui_name=cli.el['button close']).click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
