import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.schedule_backup,
    pytest.mark.testScheduleBackupInvalidationTest
]
class TestschedulebackupInvalidationTest(unittest.TestCase):
    '''
    Sel-1316:Invalidation test for every entry in the 'Schedule Backup' page.
    author: bdong
    '''
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.login = Login()
        assert_true(self.login.login())
        
    def test_scheduleBackupInvalidationTest(self):
        sob = ScheduleBackup()
        menu = Menu()
        menu.open(sob.menu_nav[0], sob.menu_nav[1])
        mid_sec = sob.be.icon(attr=sob.el['icon mid_dlg']).xpath
        hn = self.drive_data["hostname"][0]
        un = self.drive_data["username"][0]
        pd = self.drive_data["password"][0]
        dire = self.drive_data["dire"][0]
        
        self.step.genStep('Set all parameters to right values.')
        ipt_hn = sob.be.inputbox(ui_name=sob.el['inputbox def_hostname'], section=mid_sec)
        ipt_hn.set(hn) 
        ipt_un = sob.be.inputbox(ui_name=sob.el['inputbox def_use'], section=mid_sec)
        ipt_un.set(un)
        ipt_pd = sob.be.inputbox(ui_name=sob.el['inputbox def_pass'], section=mid_sec)
        ipt_pd.set(pd)
        ipt_dt = sob.be.inputbox(ui_name=sob.el['inputbox def_directory'], section=mid_sec)
        ipt_dt.set(dire)
        self.step.genStep('Reopen the dialog and click button ok.')
        sob.be.icon(attr=sob.el['icon add'], section=mid_sec).click(1)
        sob.be.button(ui_name=sob.el['button ok']).click(1)
        
        
        self.step.genStep('Clear hostname to empty and verify error message "{}" is displayed.'.format(sob.el['text err_msg_hn1']))
        ipt_hn.set('')
        assert_true(sob.be.text(ui_name=sob.el['text err_msg_hn1']).is_displayed())
        
        self.step.genStep('Input some sepcial characters in hostname and verify error messasge "{}" is displayed.'.format(sob.el['text err_msg_hn2']))
        ipt_hn.set(genRandomChar("spec_char", 6))
        assert_true(sob.be.text(ui_name=sob.el['text err_msg_hn2']).is_displayed())
        
        self.step.genStep('Leave username as empty and verify error message "{}" is displayed.'.format(sob.el['text err_msg_un1']))
        ipt_hn.set(hn)
        ipt_un.set('')
        assert_true(sob.be.text(ui_name=sob.el['text err_msg_un1']).is_displayed())
        
        self.step.genStep('Leave password as empty and verify error message "{}" is displayed.'.format(sob.el['text err_msg_pd1']))
        ipt_un.set(un)
        ipt_pd.set('')
        assert_true(sob.be.text(ui_name=sob.el['text err_msg_pd1']).is_displayed())
        
        self.step.genStep('Leave Directory as empty and verify error message "{}" is displayed.'.format(sob.el['text err_msg_dr1']))
        ipt_pd.set(pd)
        ipt_dt.set('')
        assert_true(sob.be.text(ui_name=sob.el['text err_msg_dr1']).is_displayed())
        
        spec_chars = genRandomChar("spec_char")
        spec_chars.replace('/','')
        spec_char = spec_chars[random.randint(0,len(spec_chars)-1)]
        for in_td in [spec_char, '/tmp /', 'tmp/', '/tmp@/']:
            sob.be.icon(attr=sob.be.el['common_element']['icon global_msg_close']).click(2)
            self.step.genStep('Input "{}" to Directory and verify error message "{}" is displayed.'.format(in_td, sob.el['text err_msg_dr2']))
            ipt_dt.set(in_td)
            assert_true(sob.be.text(ui_name=sob.el['text err_msg_dr2']).is_displayed())
            
        self.step.genStep('Input "/" to Directory and verify error message is closed.'.format(sob.el['text err_msg_dr1']))
        glb_msg = sob.be.text(ui_name=sob.el['text err_msg_dr2'])
        ipt_dt.set('/')
        assert_false(glb_msg.is_displayed())
        
        self.step.genStep('Input a string to port field.')
        ipt_pt = sob.be.inputbox(ui_name=sob.el['inputbox def_port'], section=mid_sec)
        ipt_pt.set(genRandomChar(length=2))
        
        self.step.genStep('Click button test and verify error message "{}" is given.'.format(sob.el['text err_msg_pt1']))
        btn_test = sob.be.button(ui_name=sob.el['button def_test'], section=mid_sec)
        btn_test.click(0.5)
        assert_true(sob.be.text(ui_name=sob.el['text err_msg_pt1']).is_displayed())
        
        for ptl in ['FTP', 'SCP']:
            self.step.genStep('Set protocol to "{}"'.format(ptl))
            sob.be.select(ui_name=sob.el['select def_protocol'], section=mid_sec).set(ptl)
            if ptl == 'FTP':
                ptl1 = 'FtpException:'
            else:
                ptl1 = 'ScpException: '
            wrong_port = str(random.randint(65536, 999999))
            err_msg = sob.el['text err_msg_pt2'].format(ptl1, wrong_port)
            self.step.genStep('Input a wrong number to port field.')
            ipt_pt.set(wrong_port)
            self.step.genStep('Click button test and verify error message "{}" is given.'.format(err_msg))
            btn_test.click(0.5)
            assert_true(sob.be.text(ui_name=err_msg).is_displayed())
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
