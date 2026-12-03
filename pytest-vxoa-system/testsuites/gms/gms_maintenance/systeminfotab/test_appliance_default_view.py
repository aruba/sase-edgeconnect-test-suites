import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.systeminfotab,
    pytest.mark.test_appliance_default_view,
    pytest.mark.sanity_test
]
class TestVerifyApplianceDefaultView(unittest.TestCase):
    """
    Verify the default view of the Appliances tab.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
            
    def getExpInfo(self, other_app = 'no'):
        app_dt = applianceGet(RestURL.SYSTEM_INFO, other_app)
        app_md = app_dt['model']
        exp_app = [app_dt['hostName'], app_dt['modelShort'], app_md[(app_md.index(' ')+1):], app_dt['biosVersion'], str(app_dt['applianceid']), app_dt['serial'].replace('-', ''), app_dt['deploymentMode'], app_dt['release'][5:]]
        return exp_app
    
    def test_verifyApplianceDefaultView(self):
        self.step.genStep("Select the system info tab from view menu.")
        tabReport = ApplianceTab()
        menu = Menu()
        menu.open(tabReport.menu_nav[0], tabReport.menu_nav[1])
        
        self.step.genStep("Verify the default view of the system info tab is correct.")
        self.expect_result = [self.getExpInfo(), self.getExpInfo('yes')]
        table_to_verify = tabReport.tb.data([tabReport.el['table sys_bdw'], tabReport.el['table up_time']], False)
        assert_true(assertRecordsEqual(self.expect_result, table_to_verify))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
