import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.scheduledjobs,
    pytest.mark.TestScheduledJobsRefresh
]
class TestScheduledJobsRefresh(unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = ScheduledJobsTab()
        menu = Menu()
        menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_ScheduledJobsRefresh(self):
        self.step.genStep('Wait for 2 minutes.')
        time.sleep(120)
        
        self.step.genStep('Verify the refresh message is "Refreshed 2 mins ago".')
        assert_true(self.report.be.text(ui_name=self.report.el['text refresh_min_msg']).is_displayed())
        
        self.step.genStep('Click on Refresh button.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
        
        self.step.genStep('Verify the refresh message is gone.')
        assert_false(self.report.be.text(ui_name=self.report.el['text refresh_min_msg']).is_existed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
