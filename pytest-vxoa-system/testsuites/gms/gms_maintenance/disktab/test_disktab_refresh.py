import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.disktab,
    pytest.mark.TestDisktabRefresh
]
class TestDiskTabRefresh(unittest.TestCase):
    """
    Verify the disks report is correct when we compare to the data from GMS database
    author:yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.report = DiskTab()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.tree.select(self.tree.el['link tree_root'])
        self.model = applianceGet(RestURL.SYSTEM_INFO, other_app='no')['modelShort']
    
    def getGmsDB(self):
        self.gms_db = self.report.parseNeConfig(selNeConfig(rest_url=self.report.rest))
        list(map(lambda x: x.insert(1, self.model), self.gms_db))
        
    def getUIReport(self):
        self.ui_rep = self.report.tb.data(columns=list(self.report.be.dict_filter(self.report.el,['table edit','table smart_data']).values()), included=False)
        
    def test_disktabRefresh(self):
        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        time.sleep(120)
        assert_true(self.report.be.text(ui_name=self.report.el['text refresh_min_msg'] % 2).is_displayed())
        
        self.step.genStep('Click on "Refresh" button and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        assert_false(self.report.be.text(ui_name=self.report.el['text refresh_min_msg'] % 2).is_existed())
        
        self.step.genStep('Verify the UI report data is consistent with GMS Database.')
        self.getUIReport()
        self.getGmsDB()
        ui_rep_orig = self.ui_rep
        self.step.genInfo('GMS UI report data: %s, GMS database data: %s.' % (self.ui_rep, self.gms_db))
        assert_true(assertRecordsEqual(self.ui_rep, self.gms_db))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

