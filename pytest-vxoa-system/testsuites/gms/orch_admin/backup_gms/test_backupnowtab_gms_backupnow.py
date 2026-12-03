import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.backupgms,
    pytest.mark.test_backupnowgms_backup,
    pytest.mark.sanity_test
]
class TestBackupTabGMSBackup(unittest.TestCase):
    """
    Verify the button 'Backup' works well in the 'Backup now' page
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.ra = RestoreApp()
        self.page = BackupNowGMSTab()

    def test_backupNowTabGMSBackup(self):
        self.step.genStep("Select one appliance,go to Maintenance --> Restore, got the len of data ")
        tree = DynaTree()
        nodes = tree.getAppliances()
        tree.select(nodes[0])
        self.ra.openRestoreDlg()
        ra_data_len_before = len(self.ra.tb.data())
        self.step.genInfo('ra_data_len_before === %s' % ra_data_len_before)
        self.ra.be.button(ui_name=self.ra.elr['button close']).click()
        
        self.step.genStep('Open the backup dialog directly.')
        gms_menu = Menu()
        gms_menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        hn = self.drive_data["hostname"][0]
        self.dire = self.drive_data["dire"][0]
        un = self.drive_data["username"][0]
        ps = self.drive_data["password"][0]
        
        self.step.genStep('Input every entries')
        list_pr = self.page.be.select(ui_name=self.page.el["select protocol"]).options
        pt = random.choice(list_pr)
        self.page.be.select(ui_name=self.page.el["select protocol"], section=self.page.el['text title']).set(pt)
        self.page.be.inputbox(ui_name=self.page.el["inputbox hostname"], section=self.page.el['text title']).set(hn)
        self.page.be.inputbox(ui_name=self.page.el["inputbox username"], section=self.page.el['text title']).set(un)
        self.page.be.inputbox(ui_name=self.page.el["inputbox password"], section=self.page.el['text title']).set(ps)
        self.page.be.inputbox(ui_name=self.page.el["inputbox directory"], section=self.page.el['text title']).set(self.dire)
        
        self.step.genStep('Verify the Message:%s' % self.page.el['text backup_successful_msg'])
        assert_true(self.page.be.button(ui_name=self.page.el['button test']).is_enabled())
        assert_true(self.page.be.button(ui_name=self.page.el['button backup']).is_enabled())
        self.page.be.button(ui_name=self.page.el['button backup'], section=self.page.el['text title']).click()
        assert_false(self.page.be.button(ui_name=self.page.el['button test']).is_enabled())
        assert_false(self.page.be.button(ui_name=self.page.el['button backup']).is_enabled())
       
        time.sleep(60)
        self.page.be.wait(300).until(self.page.be.ec.element_to_be_clickable(self.page.be.button(ui_name=self.page.el['button backup']).xpath))
        status_log = self.page.be.icon(attr=self.page.el["icon status_result"], section=self.page.el['text title']).text
        self.step.genInfo('status_log === %s' % status_log)
        
        self.step.genStep('Got the message in Status Log')
        assert_true("Backup completed" in status_log)
        
        self.step.genStep('Got the filename in Status Log')
        filename = re.findall(r' (\S+\.zip) ', status_log)[0]
        self.step.genInfo('filename === %s' % filename)
        
        self.step.genStep('Verify the filename has been uploaded to the %s in %s' % (hn,self.dire))
        login_info = {'mgmt_addr': hn, 'login': un, 'password': ps}
        self.sess = session.Traffic_Generator(login_info)
        self.sess.execute('cd %s' % self.dire)
        self.dire_filename = self.dire+filename
        filename_ftp = self.sess.execute('ls %s' % self.dire_filename)
        assert_false("No such file or directory" in filename_ftp) 
        
        self.step.genStep('Verify the values of every entry as before when open the web page Backup now again')
        self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['text title']).click()
        gms_menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        assert_equal(hn,self.page.be.inputbox(ui_name=self.page.el['inputbox hostname'], section=self.page.el['text title']).value)
        assert_equal(un,self.page.be.inputbox(ui_name=self.page.el['inputbox username'], section=self.page.el['text title']).value)
        assert_equal(self.dire,self.page.be.inputbox(ui_name=self.page.el['inputbox directory'], section=self.page.el['text title']).value)
        
        self.step.genStep('Verify the table has been added one new row data in Maintenance --> Restore')
        self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['text title']).click()
        self.ra.openRestoreDlg()
        ra_data_len_after = len(self.ra.tb.data())
        self.step.genInfo('ra_data_len_after === %s' % ra_data_len_after)
        self.ra.be.button(ui_name=self.ra.elr['button close']).click()
        if ra_data_len_before == 30:
            assert_equal(ra_data_len_after,ra_data_len_before)
        else:
            assert_equal(ra_data_len_after,ra_data_len_before + 1)
        
    def tearDown(self):
        try:
            if self.sess:
                self.sess.execute('rm -f %s* ' % self.dire)
                self.sess.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
