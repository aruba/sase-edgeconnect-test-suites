import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.schedule_backup,
    pytest.mark.testScheduleBackupClickLink
]
class TestschedulebackupClickLink(unittest.TestCase):
    '''
    Sel-1318:Verify link " View Currently Scheduled Jobs" works well.
    author: bdong
    '''
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.login = Login()
        assert_true(self.login.login())
        
    def test_scheduleBackupClickLink(self):
        sob = ScheduleBackup()
        self.step.genStep('Open main dialog.')
        menu = Menu()
        menu.open(sob.menu_nav[0], sob.menu_nav[1])
        shj = sob.be.el['gms_main_menu']['link tabs_scheduled_jobs']
        
        self.step.genStep('Click link "{}".'.format(sob.el['text def_view_jobs']))
        whl_dlg = sob.be.icon(attr=sob.el['icon whole'])
        sob.be.icon(attr=sob.el['icon link_to_tab_shj']).click()
        
        self.step.genStep('Verify dialog of schedule backup is closed.')
        assert_false(whl_dlg.is_existed())
        
        self.step.genStep('Verify tab about scheduled & Historical jobs is opened and is current one.')
        tabs_bar = sob.be.icon(attr=sob.be.el['common_element']['icon tabs_bar'])
        tab_shj= sob.be.icon(attr=sob.be.el['common_element']['icon cur_tab'], section=tabs_bar.xpath)
        assert_equal(tab_shj.text, shj)
        
        self.step.genStep('Swtich current tab to other one.')
        sob.be.link(ui_name=sob.be.el['gms_main_menu']['link tabs_dashboard'], section=tabs_bar.xpath).click(1)
        
        self.step.genStep('Open main dialog again and click link "{}".'.format(sob.el['text def_view_jobs']))
        menu.open(sob.menu_nav[0], sob.menu_nav[1])
        whl_dlg = sob.be.icon(attr=sob.el['icon whole'])
        sob.be.icon(attr=sob.el['icon link_to_tab_shj']).click()
        
        self.step.genStep('Verify dialog of schedule backup is closed.')
        assert_false(whl_dlg.is_existed())
        
        self.step.genStep('Verify current tab is switched to "{0}" and no other "{0}" tab is opened again.'.format(shj))
        tabs_bar = sob.be.icon(attr=sob.be.el['common_element']['icon tabs_bar'])
        tab_shj= sob.be.icon(attr=sob.be.el['common_element']['icon cur_tab'], section=tabs_bar.xpath)
        assert_equal(tab_shj.text, shj)
        assert_equal(tabs_bar.text.count(shj),1)
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
