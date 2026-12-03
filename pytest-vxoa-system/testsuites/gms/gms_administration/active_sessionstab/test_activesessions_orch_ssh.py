import pytest
from api.common.gms_dependency import *
import session

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.activesessions,
    pytest.mark.test_activesessions_orch_ssh
]
class TestActiveSessionsOrchSsh(unittest.TestCase):
    """
    Verify correct data will be displayed when a new ssh login to gms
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
        
    def test_ActiveSessionsOrchSsh(self):
        self.before()
        
        self.step.genStep("login to gms using ssh command")
        gms = GmsTestGlobals.getGMSHost()
        gms_session = session.Gms_Shell(gms)
        
        time.sleep(1)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click(1)
        self.step.genStep('Verify the UI report data is consistent with GMS rest data.')
        self.getUIReport()
        self.getRest()
        self.step.genInfo('Rest data: %s, GMS UI data: %s.' % (self.ap_rst, self.ui_rep))
        assert_true(assertRecordsEqual(self.ap_rst, self.ui_rep))
        
        self.step.genStep("logout from gms in ssh command")
        gms_session.close()
        
        self.step.genStep("compare with the rest and UI report")
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click(1)
        self.getUIReport()
        self.getRest()
        self.step.genInfo('Rest data: %s, GMS UI data: %s.' % (self.ap_rst, self.ui_rep))
        assert_true(assertRecordsEqual(self.ap_rst, self.ui_rep))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
        
        
        
