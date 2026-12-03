import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.activesessions,
    pytest.mark.test_activesessions_app_ssh
]
class TestActiveSessionsAppSsh(unittest.TestCase):
    """
    Verify correct data will be displayed when a new ssh login to appliance
    author: zzhou
    """
    def init(self):
        self.report = ActiveSessions(False)
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.init()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.app1 = ApMgmGlobals.getAppliance()
        self.app2 = ApMgmGlobals.getOtherAppliance()
    
    def before(self):
        self.step.genStep("click Appliance button first")
        self.report.be.button(ui_name=self.report.el['button def_app']).click(2)
        
    def getUIReport(self):
        #Hook the 'getUIReport' method for getting data from UI report.
        self.ui_rep = self.report.tb.data(columns=self.report.el['table idle'],included=False)
             
    def getRest(self):
        #Hook the 'getRest' method for getting data from Rest API.
        rest1 = applianceGet(self.report.rest, other_app='no')
        rest2 = applianceGet(self.report.rest, other_app='yes')
        rest_config = [[self.app1['name'].upper(),rest1],[self.app2['name'].upper(),rest2]]
        self.step.genInfo(rest_config)
        self.ap_rst = self.report.parseNeConfig(rest_config)
        self.step.genStep("get the rest data firstly")
        self.step.genInfo(self.ap_rst)
        
    def test_ActiveSessionsAppSsh(self):
        self.before()
        self.step.genStep("login to appliance using ssh command")
        self.spsession = ApplianceSession(self.app2)
        self.sp_a = ApplianceSession(self.app1)
        
        time.sleep(1)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click(1)
        self.step.genStep('Verify the UI report data is consistent with Appliance rest data.')
        self.getUIReport()
        self.getRest()
        self.step.genInfo('Rest data: %s, GMS UI data: %s.' % (self.ap_rst, self.ui_rep))
        assert_true(assertRecordsEqual(self.ap_rst, self.ui_rep))
        
        self.step.genStep("logout from appliance in ssh command")
        self.spsession.close()
        self.sp_a.close()
        
        self.step.genStep('Click on "Refresh" button again.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click(1)

        self.step.genStep('Verify the GMS UI report data is consistent with the data.')
        self.getUIReport()
        self.getRest()
        self.step.genInfo('Current GMS UI report: %s, Rest report: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


