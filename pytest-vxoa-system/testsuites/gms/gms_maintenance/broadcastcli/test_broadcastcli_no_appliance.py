import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.broadcastcli,
    pytest.mark.broadcastcliTC_04
]
class TestBroadcastCliNoApplianceSelected(unittest.TestCase):
    """
    Verify the dialog of broadcast CLI is popped out successfully while no appliance is selected.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())

    def test_broadcastCliNoApplianceSelected(self):
        self.step.genStep("Deselect all the nodes")
        tree = DynaTree()
        tree.disselect(self.drive_data["tree_root"][0])
        self.step.genStep("Click 'Broadcast CLI' link in Maintenance menu")
        cli = BroadcastCli()
        menu = Menu()
        menu.open(cli.menu_nav[0],cli.menu_nav[1])
        
        self.step.genStep("Verify the title of 'Broadcast CLI' dialog is '%s'." % cli.el['text title'])
        assert_equal(cli.el['text title'], cli.be.icon(attr=cli.be.el['common_element']['icon dialog_title'],attr_partial=False,ignore_hidden=True,comment='Title').text)
        
        self.step.genStep('Close this dialog.')
        cli.be.button(ui_name=cli.el['button close']).click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
