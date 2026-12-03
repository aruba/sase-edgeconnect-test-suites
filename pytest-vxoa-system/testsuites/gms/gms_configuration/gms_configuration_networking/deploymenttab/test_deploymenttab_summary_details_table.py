import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_summary_details_table
]
class TestDeploymentTabSummaryDetailsTable(unittest.TestCase):
    """
    Verify 'Deployment Details' table data is consistent with Appliance rest
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.report = DeploymentTab()

    def test_DeploymentTabSummaryDetailsTable(self):
        this_app = ApMgmGlobals.getAppliance()
        this_app_ip = this_app['mgmt_addr']
        this_app_name = this_app['name'].upper()
        this_app_node = this_app_ip + ' (' + this_app_name + ')'
        self.tree.select(this_app_node)

        self.step.genStep('Open the Deployment-details directly.')
        gms_menu = Menu()
        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep('Click the details image, go to the details page.')
        row_xpath = self.report.tb.select(column=self.report.el['table s_details'],row=1,click=None)
        self.report.be.icon(attr=self.report.el['icon detail'], section=row_xpath['xpath']).click(1)
        
        self.step.genStep('Verify the UI report data is consistent with Appliance rest.')
        ui_rep = self.report.d_tb.data()
        rest = applianceGet(RestURL.DEPLOYMENT)
        rest_rep = self.report.parseDbDetails(rest)
        self.step.genInfo('ui_rep================%s.'% ui_rep)
        self.step.genInfo('rest_rep================%s.'% rest_rep)
        assert_true(assertRecordsEqual(ui_rep,rest_rep))
        
        self.report.be.button(ui_name=self.report.el['button close'],section=self.report.el['text deployment_details']).click(1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

