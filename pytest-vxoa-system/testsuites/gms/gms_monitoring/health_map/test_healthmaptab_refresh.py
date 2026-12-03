import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.healthmaptab,
    pytest.mark.test_healthmaptab_refresh
]
class TestHealthmapTabRefresh(unittest.TestCase):
    """
    sel-1383:Verify the function of button "Refresh" works well
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = HealthmapTab()
        Menu().open(self.report.menu_nav[0],self.report.menu_nav[1])
    
    def test_HealthmapTabRefresh(self):
        self.step.genStep("Click on button Refresh.")
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify update time label is blank.")
        assert_false(self.report.be.icon(attr=self.report.el['icon update_time']).text)
        
        self.step.genStep("Wait for 2 minutes.")
        time.sleep(120)
        
        self.step.genStep("Verify update time label is changed to '2 mins'.")
        assert_equal(self.report.be.icon(attr=self.report.el['icon update_time']).text, '2 mins')
        
        self.step.genStep("Click on button Refresh again.")
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify update time label is restored to blank.")
        assert_false(self.report.be.icon(attr=self.report.el['icon update_time']).text)
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
