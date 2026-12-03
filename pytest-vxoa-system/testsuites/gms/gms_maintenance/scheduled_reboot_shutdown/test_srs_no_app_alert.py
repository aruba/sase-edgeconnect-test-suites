import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.scheduled_reboot_shutdown,
    pytest.mark.test_SrsNoAppSelect
]
class TestSrsNoAppAlert(unittest.TestCase):
    """
    Verify dialog of schedule is popped out while no appliance is selected.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SrsNoAppAlert(self):
        self.step.genStep('Click menu to open the schedule window.')
        menu = Menu()
        menu.open(menu.el['link administration'], menu.el['link mtn_scheduled_srs'])
        self.srs = srs = ScheduleRS()
        
        self.step.genStep('Verify the schedule window is popped out.')
        self.sche_dlg = srs.be.icon(attr=srs.el['icon schedule_dialog'], attr_partial=False)
        assert_true(self.sche_dlg.is_displayed())
        
    def tearDown(self):
        try:
            self.srs.be.button(ui_name=self.srs.el['button def_cancel'], section=self.sche_dlg.xpath).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
