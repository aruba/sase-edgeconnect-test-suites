import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_details_refresh
]
class TestDeploymentTabDetailsRefresh(unittest.TestCase):
    """
    Verify 'Refresh' button works correctly in Deployment-details Report.
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.report = DeploymentTab(False)

    def test_DeploymentTabDetailsRefresh(self):
        self.tree.select(self.tree.el['link tree_root'])
        
        self.step.genStep('Open the Deployment-details directly.')
        gms_menu = Menu()
        gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.report.be.button(ui_name=self.report.el['button def_details']).click(1)
        
        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        time.sleep(120)
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '2 mins')
        
        self.step.genStep('Click on "Refresh" button and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '')
        
        self.step.genStep('Verify the UI report data is consistent with GMS database.')
        ui_rep = self.report.tb.data(columns=[self.report.el['table edit']], included=False)
        
        gms_db = selNeConfig(rest_url=self.report.rest)
        ap_db = self.report.parseNeConfig(gms_db)
        self.step.genInfo('ap_db========%s' % ap_db)
        self.step.genInfo('ui_rep========%s' % ui_rep)
        assert_true(assertRecordsEqual(ui_rep,ap_db))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
