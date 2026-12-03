import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.scheduled_reboot_shutdown,
    pytest.mark.test_SrsLinkScheduleJob
]
class TestSrsLinkScheduleJob(unittest.TestCase):
    """
    Sel-525: Verify the link "View Currently Scheduled Jobs" works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def __verifyTabSchJob(self):
        self.step.genStep('Verify only one "%s" tab is opened.' % self.menu.el['link tabs_scheduled_jobs'])
        tabnav = TabNav()
        opened_tabs = tabnav.openedTabs()
        self.step.genInfo("Navigation: %s" % opened_tabs)
        assert_true(self.menu.el['link tabs_scheduled_jobs'] in opened_tabs)
        assert_equal(opened_tabs.count(self.menu.el['link tabs_scheduled_jobs']),1)
        
        self.step.genStep('Verify "%s" tab is navigated.' % self.menu.el['link tabs_scheduled_jobs'])
        assert_equal(tabnav.activeTab(), self.menu.el['link tabs_scheduled_jobs'])
    
    def test_SrsLinkScheduleJob(self):
        self.step.genStep('Select all the appliances in the tree menu.')
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        
        self.step.genStep('Click menu to open the schedule window.')
        self.menu = menu = Menu()
        menu.open(menu.el['link administration'], menu.el['link mtn_scheduled_srs'])
        self.srs = srs = ScheduleRS()
        
        self.step.genStep('Click the link "%s".' % srs.el['text def_view_jobs'])
        dlg_sec = srs.be.icon(attr=srs.el['icon schedule_dialog'], attr_partial=False).xpath
        srs.be.text(ui_name=srs.el['text def_view_jobs'], section=dlg_sec).click(3)
        self.__verifyTabSchJob()
        
        self.step.genStep('Click the link "%s" again.' % srs.el['text def_view_jobs'])
        menu.open(menu.el['link administration'], menu.el['link mtn_scheduled_srs'])
        srs.be.text(ui_name=srs.el['text def_view_jobs'], section=dlg_sec).click(3)
        self.__verifyTabSchJob()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
