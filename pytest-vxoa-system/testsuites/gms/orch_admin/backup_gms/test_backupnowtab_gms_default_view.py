import pytest
from api.common.gms_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.backupgms,
    pytest.mark.test_backupgms_default_view,
    pytest.mark.sanity_test
]
class TestBackupNowTabDefaultView(unittest.TestCase):
    """
    Verify the default view of backupnow tab
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = BackupNowGMSTab()

    def test_backupNowTabDefaultView(self):
        self.step.genStep('Open the backup dialog directly.')
        gms_menu = Menu()
        gms_menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify the title is displayed .')
        self.page.be.text(ui_name=self.page.el['text title']).is_displayed()
        
        self.step.genStep('Verify the button is displayed .')
        self.page.be.button(ui_name=self.page.el['button test']).is_displayed()
        self.page.be.button(ui_name=self.page.el['button backup']).is_displayed()
        self.page.be.button(ui_name=self.page.el['button close']).is_displayed()
        
        self.step.genStep('Verify the inputbox is displayed .')
        self.page.be.inputbox(ui_name=self.page.el['inputbox hostname']).is_displayed()
        self.page.be.inputbox(ui_name=self.page.el['inputbox username']).is_displayed()
        self.page.be.inputbox(ui_name=self.page.el['inputbox password']).is_displayed()
        self.page.be.inputbox(ui_name=self.page.el['inputbox directory']).is_displayed()
        self.page.be.inputbox(ui_name=self.page.el['inputbox port']).is_displayed()
        self.page.be.text(ui_name=self.page.el['text status']).is_displayed()
        
        self.step.genStep('Verify the dailog will be closed after clicking the close button')
        backup_element = self.page.be.text(ui_name=self.page.el['text title'])
        assert_true(backup_element.is_existed())
        self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['text title']).click()
        assert_false(backup_element.is_existed())
        
        self.step.genStep('Verify the dailog will be closed after clicking "x" ')
        gms_menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        backup_element = self.page.be.text(ui_name=self.page.el['text title'])
        assert_true(backup_element.is_existed())
        self.page.be.button(ui_name=self.page.el['button close_x'], section=self.page.el['text title']).click()
        assert_false(backup_element.is_existed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
