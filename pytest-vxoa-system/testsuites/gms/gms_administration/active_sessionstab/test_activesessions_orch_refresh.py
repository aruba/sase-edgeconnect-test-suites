import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.activesessions,
    pytest.mark.test_activesessions_orch_refresh
]
class TestActiveSessionsOrchRefresh(unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh"  buttons.
    author: zzhou
    """
    def init(self):
        self.report = ActiveSessions(True)
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.init()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
    
    def before(self):
        self.step.genStep("click Orchestrator button first")
        self.report.be.button(ui_name=self.report.el['button def_orch']).click(1)
        
    def getUIReport(self):
        #Hook the 'getUIReport' method for getting data from UI report.
        self.ui_rep = self.report.tb.data(columns=self.report.el['table idle'],included=False)
        
    def getRest(self):
        #Hook the 'getRest' method for getting data from Rest API.
        self.ap_rst = self.report.parseRest(getGmsRestSession(self.report.rest))   
        self.step.genInfo(self.ap_rst)

    def test_ActiveSessionsOrchRefresh(self):
        self.before()

        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        time.sleep(120)
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '2 mins')
        #Click on "Refresh" button
        self.step.genStep('Click on "Refresh" button and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '')
        
        #Verify the UI report data is consistent with GMS Rest data
        self.step.genStep('Verify the UI report data is consistent with GMS rest data.')
        self.getUIReport()
        self.getRest()
        ui_rep_orig = self.ui_rep
        self.step.genInfo('Rest data: %s, GMS UI data: %s.' % (self.ap_rst, self.ui_rep))
        assert_true(assertRecordsEqual(self.ap_rst, self.ui_rep))
        
        #Click on "Refresh" button again.
        self.step.genStep('Click on "Refresh" button again.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        
        #Verify the GMS UI report data is consistent with the original data.
        self.step.genStep('Verify the GMS UI report data is consistent with the original data.')
        self.getUIReport()
        self.step.genInfo('Current GMS UI report: %s, original GMS UI report: %s.' % (self.ui_rep, ui_rep_orig))
        assert_true(assertRecordsEqual(self.ui_rep, ui_rep_orig))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
