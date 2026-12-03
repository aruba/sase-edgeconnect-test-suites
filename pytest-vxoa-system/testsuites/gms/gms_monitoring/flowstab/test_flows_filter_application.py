import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_filter_application
]
class TestFltFilterApplication(unittest.TestCase):
    """
    Verify the filter Application correctly
    author: rwei 
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.ft = FlowsTab()
        menu = Menu()
        tabnav = TabNav()
        menu.open(self.ft.menu_nav[0],self.ft.menu_nav[1])
        tree = DynaTree()
        appname = tree.getAppliances()
        tree.select(appname[random.randint(0,len(appname)-1)])
        
        self.ports = self.drive_data["ports"]
        self.num_flows = len(self.ports)
        self.tgs_info = createAllTgInfos()
    
    def test_fltFilterApplication(self):
        self.step.genStep("Check if flows table is empty")
        assert_true(self.ft.verifyCurrFlowsCount())

        self.step.genStep("Generate %d flows" % self.num_flows)
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], self.ports)

        self.step.genStep("Verify %d flows are shown" % self.num_flows)
        assert_true(self.ft.verifyCurrFlowsCount(expected = self.num_flows))
        appcol = self.ft.data(columns=[self.ft.el['table application']])
        self.step.genStep("Get statistics of applications")
        apps = {}
        for app in appcol:
            if app[0] == 'https': continue
            if not app[0] in apps:
                apps[app[0]] = 1
            else:
                apps[app[0]] += 1
        self.step.genInfo("count of flows for each application: %s" % apps)

        self.step.genStep("Apply Application filter for each app and verify flow count")
        refresh_btn = self.ft.be.icon(attr=self.ft.el['icon refresh_btn'],ignore_hidden=True).xpath
        for app in list(apps.keys()):
            self.step.genInfo("Select %s" % app)
            self.ft.be.select(ui_name=self.ft.el['select def_application']).set(app if app !='Unknown' else "unassigned")
            assert_true(self.ft.verifyCurrFlowsCount(expected = apps[app]))
            assert_true(assertRecordsEqual([[app]], self.ft.data(columns=[self.ft.el['table application']])))

    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSendTrafficsByIperf(self.tgs_info[0],self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
            restoreFlowsFilters()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
