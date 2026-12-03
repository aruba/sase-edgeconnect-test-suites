import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_active_refresh
]
class TestAlarmsActiveRefresh(unittest.TestCase):
    """
    Verify the function of button 'Refresh' in alarms-Active tab
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        menu = Menu()
        self.report = AlarmTab()
        menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
    def test_alarmsActiveRefresh(self):
        self.step.genStep("Go to the active page.")
        self.report.be.button(ui_name=self.report.el['button def_active']).click(2)
        
        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        time.sleep(120)
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '2 mins')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '')
        
        self.step.genStep('Verify the UI report data is consistent with GMS Database.')
        self.ui_rep = self.report.tb.data()
        self.rest_db = self.report.parseGMSalarmsActiveRest(getGmsRestSession(GmsRestURL.ALARM_GMS),None)
        self.step.genInfo('GMS UI report data: %s, GMS rest data: %s.' % (self.ui_rep, self.rest_db))
        assert_true(assertRecordsEqual(self.ui_rep, self.rest_db))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
