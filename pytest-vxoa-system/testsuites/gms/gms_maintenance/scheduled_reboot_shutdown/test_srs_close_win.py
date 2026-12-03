import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.scheduled_reboot_shutdown,
    pytest.mark.test_SrsCloseWin
]
class TestSrsCloseWin(unittest.TestCase):
    """
    Sel-528:Verify the window 'Schedule Reboot/Shutdown' can be closed.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SrsCloseWin(self):
        self.step.genStep('Select all the appliances in the tree menu.')
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        
        self.step.genStep('Click menu to open the schedule window.')
        menu = Menu()
        menu.open(menu.el['link administration'], menu.el['link mtn_scheduled_srs'])
        self.srs = srs = ScheduleRS()
        
        self.step.genStep('Verify the schedule window is popped out.')
        self.sche_dlg = srs.be.icon(attr=srs.el['icon schedule_dialog'], attr_partial=False)
        assert_true(self.sche_dlg.is_displayed())
        dlg_sec = self.sche_dlg.xpath
        
        self.step.genStep('Click icon "X".')
        icon_x = srs.be.icon(attr=srs.el['icon title_close'], section=dlg_sec)
        icon_x.click(0.5)
        
        self.step.genStep('Verify the window is closed.')
        assert_false(icon_x.is_existed())
        
        self.step.genStep('Open the schedule window again.')
        menu = Menu()
        menu.open(menu.el['link administration'], menu.el['link mtn_scheduled_srs'])
        self.sche_dlg = srs.be.icon(attr=srs.el['icon schedule_dialog'], attr_partial=False)
        dlg_sec = self.sche_dlg.xpath
        
        self.step.genStep('Click button cancel.')
        btn_cancel = srs.be.button(ui_name=srs.el['button def_cancel'], section=dlg_sec)
        btn_cancel.click(0.5)
        
        self.step.genStep('Verify the window is closed.')
        assert_false(btn_cancel.is_existed())
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
