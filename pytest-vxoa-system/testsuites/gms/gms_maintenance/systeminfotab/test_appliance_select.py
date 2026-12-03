import pytest
from api.common.gms_dependency import *
from api.common.appliancerestsession import RestURL, applianceGet

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.systeminfotab,
    pytest.mark.test_appliance_select
]
class TestApplianceSelect(unittest.TestCase):
    """
    Verify the details displayed in the GMS when we select an Appliance.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.tree = DynaTree()
        self.report = ApplianceTab()
        self.colN2C = self.drive_data["name_columes"] #columes Need to Check to verify the details displayed.
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        this_app = ApMgmGlobals.getAppliance()
        other_app = ApMgmGlobals.getOtherAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.appliance_2 = other_app['mgmt_addr'] + ' ' + '(' + other_app['name'].upper() + ')'
        self.expect_result = []
        
    def getExpInfo(self, other_app = 'no'):
        app_dt = applianceGet(RestURL.SYSTEM_INFO, other_app)
        app_md = app_dt['model']
        exp_app = [app_dt['hostName'], app_dt['modelShort'], app_md[(app_md.index(' ')+1):], app_dt['biosVersion'], str(app_dt['applianceid']), app_dt['serial'].replace('-', ''), app_dt['deploymentMode'], app_dt['release'][5:]]
        return exp_app
    
    def test_appliance_select(self):
        self.step.genStep("Select appliance 1 from node tree.")
        self.tree.select(self.appliance_1)
        
        self.step.genStep("Verify the details of appliance 1 is dispalyed in web page.")
        table_to_verify = self.report.tb.data([self.report.el['table sys_bdw'], self.report.el['table up_time']], False)
        exp_app1 = self.getExpInfo()
        self.expect_result.append(exp_app1)
        assert_equal(self.expect_result, table_to_verify)

        self.step.genStep("Select appliance 2 from node tree.")
        self.tree.select(self.appliance_2)
        Sel().refresh()
        
        self.step.genStep("Verify the details of appliance 2 is dispalyed in web page.")
        table_to_verify = self.report.tb.data([self.report.el['table sys_bdw'], self.report.el['table up_time']], False)
        exp_app2 = self.getExpInfo('yes')
        self.expect_result.append(exp_app2)
        assert_true(assertRecordsEqual(self.expect_result, table_to_verify))

        self.step.genStep("Disselect appliance 2 from node tree.")
        self.tree.disselect(self.appliance_2)
        Sel().refresh()
        
        self.step.genStep("Verify the details of appliance 2 isn't dispalyed in web page.")
        table_to_verify = self.report.tb.data([self.report.el['table sys_bdw'], self.report.el['table up_time']], False)
        self.expect_result.pop()
        assert_equal(self.expect_result, table_to_verify)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
