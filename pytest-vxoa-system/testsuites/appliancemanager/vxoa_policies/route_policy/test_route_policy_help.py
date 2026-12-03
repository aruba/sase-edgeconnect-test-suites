import pytest
from api.common.apmgm_dependency import *
pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_help
]
class TestRoutePolicyHelp(unittest.TestCase):
    """
    Verify the help content in 'Route Policy' will be displayed after clicking help link.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_routePolicyHelp(self):
        rp = Route()
        el = rp.be.el['vxoa_conf_policy']
        self.step.genStep("Click the help link, and check the help content is displayed.")
        
        rp.be.text(ui_name = el['text help']).click(2)
        assert_true(rp.be.icon(attr = el['icon help_content'], comment='Help Content').is_displayed())
        
        self.step.genStep("Click the help link, and check the help content is disappeared.")
        rp.be.text(ui_name = el['text help']).click(2)
        assert_false(rp.be.icon(attr = el['icon help_content'], comment='Help Content').is_displayed())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
