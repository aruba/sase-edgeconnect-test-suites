import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.backupgms,
    pytest.mark.test_backupgms_test
]
class TestBackupNowTabGMSTest(unittest.TestCase):
    """
    Verify the button 'Test' works well in the 'Backup now' page
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = BackupNowGMSTab()

    def test_backupNowTabGMSTest(self):
        self.step.genStep('Open the backup dialog directly.')
        gms_menu = Menu()
        gms_menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        if self.page.be.inputbox(ui_name=self.page.el["inputbox hostname"], section=self.page.el['text title']).value == "":
            self.step.genStep('Verify the status of button "Test" and "Backup" is disable.')
            assert_false(self.page.be.button(ui_name=self.page.el['button test']).is_enabled())
            assert_false(self.page.be.button(ui_name=self.page.el['button backup']).is_enabled())
        
        self.step.genStep('Input every entries')
        list_pr = self.page.be.select(ui_name=self.page.el["select protocol"]).options
        pt = random.choice(list_pr)
        self.page.be.select(ui_name=self.page.el["select protocol"], section=self.page.el['text title']).set(pt)
        hn = self.drive_data["hostname"][0]
        dire = self.drive_data["dire"][0]
        un = self.drive_data["username"][0]
        self.page.be.inputbox(ui_name=self.page.el["inputbox hostname"], section=self.page.el['text title']).set(hn)
        self.page.be.inputbox(ui_name=self.page.el["inputbox username"], section=self.page.el['text title']).set(un)
        self.page.be.inputbox(ui_name=self.page.el["inputbox password"], section=self.page.el['text title']).set(self.drive_data["password"][0])
        self.page.be.inputbox(ui_name=self.page.el["inputbox directory"], section=self.page.el['text title']).set(dire)
        port = self.page.be.inputbox(ui_name=self.page.el["inputbox port"], section=self.page.el['text title']).value
        
        self.step.genStep('Verify the Message:%s' % self.page.el['text save_successful_msg'] % (pt, hn, port, dire, un))
        self.page.be.button(ui_name=self.page.el['button test'], section=self.page.el['text title']).click()
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        self.page.be.wait(5).until(self.page.be.ec.visibility_of_element_located(msg_bar.xpath))
        assert_equal(msg_bar.text, self.page.el['text save_successful_msg'] % (pt, hn, port, dire, un))
        assert_true(self.page.be.button(ui_name=self.page.el['button test']).is_enabled())
        assert_true(self.page.be.button(ui_name=self.page.el['button backup']).is_enabled())
        
    def tearDown(self):
        try:
            self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['text title']).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
