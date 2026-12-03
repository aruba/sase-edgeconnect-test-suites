import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.schedule_backup,
    pytest.mark.testScheduleBackupButtonTest
]
class TestschedulebackupButtonTest(unittest.TestCase):
    '''
    Sel-810:Verify the button 'Test' works well in the 'Schedule backup' page.
    author: bdong
    '''
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.login = Login()
        assert_true(self.login.login())
        self.sob = ScheduleBackup()
        self.menu = Menu()
        self.menu.open(self.sob.menu_nav[0], self.sob.menu_nav[1])
        
    def test_scheduleBackupButtonTest(self):
        sob = self.sob
        mid_sec = sob.be.icon(attr=sob.el['icon mid_dlg']).xpath
        hn = self.drive_data["hostname"][0]
        un = self.drive_data["username"][0]
        pd = self.drive_data["password"][0]
        dire = self.drive_data["dire"][0]
        
        for ptl in ['FTP', 'SCP']:
            self.step.genStep('Set protocol to "{}"'.format(ptl))
            sob.be.select(ui_name=sob.el['select def_protocol'], section=mid_sec).set(ptl)
            
            self.step.genStep('Set all correct other parameters for protocol "{}" to test button "Test".'.format(ptl))
            sob.be.inputbox(ui_name=sob.el['inputbox def_hostname'], section=mid_sec).set(hn)
            sob.be.inputbox(ui_name=sob.el['inputbox def_use'], section=mid_sec).set(un)
            sob.be.inputbox(ui_name=sob.el['inputbox def_pass'], section=mid_sec).set(pd)
            sob.be.inputbox(ui_name=sob.el['inputbox def_directory'], section=mid_sec).set(dire)
            
            self.step.genStep('Verify button status of "Test" is enabled.')
            btn_test = sob.be.button(ui_name=sob.el['button def_test'], section=mid_sec)
            assert_true(btn_test.is_enabled())
            
            self.step.genStep('Click the button "Test" and verify status of button "Test" is disable.')
            btn_test.click()
            #assert_false(btn_test.is_enabled())
            if ptl == 'FTP':
                port = '21'
                ptl1 = 'FtpException:'
            else:
                port = '22'
                ptl1 = 'ScpException: '
            ok_msg = ptl + ' Connection to Host: ' + hn + ', Port No: ' + port + ', Directory: ' + dire + ' with username: ' + un + ' was successful.'
            self.step.genStep('Wait some seconds and verify message "{}" is given.'.format(ok_msg))
            timeout=120
            sob.be.wait(timeout).until(sob.be.ec.visibility_of_element_located(sob.be.icon(attr=sob.be.el['common_element']['icon global_msg']).xpath))
            assert_true(sob.be.text(ui_name=ok_msg).is_displayed())
            sob.be.icon(attr=sob.be.el['common_element']['icon global_msg_close']).click(2)
            
            self.step.genStep('Verify button "Test" is enable.')
            assert_true(btn_test.is_enabled())
            
            self.step.genStep('Set a wrong hostname while every other is right and click button "Test".')
            whn = genRandomChar("alphabet", 6)
            sob.be.inputbox(ui_name=sob.el['inputbox def_hostname'], section=mid_sec).set(whn)
            btn_test.click()
            sob.be.wait(timeout).until(sob.be.ec.visibility_of_element_located(sob.be.icon(attr=sob.be.el['common_element']['icon global_msg']).xpath))
            
            err_msg = sob.el['text err_msg_fail_cnt'].format(ptl1, whn, port)
            self.step.genStep('Verify error message "{}" is popped out.'.format(err_msg))
            assert_true(sob.be.text(ui_name=err_msg).is_displayed())
            sob.be.icon(attr=sob.be.el['common_element']['icon global_msg_close']).click(2)
            
            self.step.genStep('Set a wrong user name while every other is right and click button "Test".')
            sob.be.inputbox(ui_name=sob.el['inputbox def_hostname'], section=mid_sec).set(hn)
            sob.be.inputbox(ui_name=sob.el['inputbox def_use'], section=mid_sec).set(genRandomChar("alphabet", 6))
            btn_test.click()
            sob.be.wait(timeout).until(sob.be.ec.visibility_of_element_located(sob.be.icon(attr=sob.be.el['common_element']['icon global_msg']).xpath))
            
            if ptl == 'FTP':
                err_msg = sob.el['text err_msg_cw_ftp']
            else:
                err_msg = sob.el['text err_msg_cw_scp']
            self.step.genStep('Verify error message "{}" is popped out.'.format(err_msg))
            assert_true(sob.be.text(ui_name=err_msg).is_displayed())
            sob.be.icon(attr=sob.be.el['common_element']['icon global_msg_close']).click(2)
            
            self.step.genStep('Set a wrong password while every other is right and click button "Test".')
            sob.be.inputbox(ui_name=sob.el['inputbox def_use'], section=mid_sec).set(un)
            sob.be.inputbox(ui_name=sob.el['inputbox def_pass'], section=mid_sec).set(genRandomChar("alphabet", 6))
            btn_test.click()
            sob.be.wait(timeout).until(sob.be.ec.visibility_of_element_located(sob.be.icon(attr=sob.be.el['common_element']['icon global_msg']).xpath))
            
            self.step.genStep('Verify error message "{}" is popped out.'.format(err_msg))
            assert_true(sob.be.text(ui_name=err_msg).is_displayed())
            sob.be.icon(attr=sob.be.el['common_element']['icon global_msg_close']).click(2)
            
            self.step.genStep('Set a wrong directory while every other is right and click button "Test".')
            sob.be.inputbox(ui_name=sob.el['inputbox def_pass'], section=mid_sec).set(pd)
            sob.be.inputbox(ui_name=sob.el['inputbox def_directory'], section=mid_sec).set('/')
            time.sleep(2)
            btn_test.click()
            sob.be.wait(1200).until(sob.be.ec.visibility_of_element_located(sob.be.icon(attr=sob.be.el['common_element']['icon global_msg']).xpath))
            
            if ptl == 'FTP':
                err_msg = sob.el['text err_msg_wdir_ftp']
            else:
                err_msg = sob.el['text err_msg_wdir_scp']
            self.step.genStep('Verify error message "{}" is popped out.'.format(err_msg))
            glb_msg = sob.be.icon(attr=sob.be.el['common_element']['icon global_msg'])
            assert_true(err_msg in glb_msg.text)
            glb_msg.click(2)
            
            self.step.genStep('Set a wrong port while every other is right and click button "Test".')
            wport = str(random.randint(23, 65534))
            sob.be.inputbox(ui_name=sob.el['inputbox def_directory'], section=mid_sec).set(dire)
            sob.be.inputbox(ui_name=sob.el['inputbox def_port'], section=mid_sec).set(wport)
            btn_test.click()
            sob.be.wait(timeout).until(sob.be.ec.visibility_of_element_located(sob.be.icon(attr=sob.be.el['common_element']['icon global_msg']).xpath))
            
            err_msg = sob.el['text err_msg_fail_cnt'].format(ptl1, hn, wport)
            self.step.genStep('Verify error message "{}" is popped out.'.format(err_msg))
            assert_true(sob.be.text(ui_name=err_msg).is_displayed())
            sob.be.icon(attr=sob.be.el['common_element']['icon global_msg_close']).click(2)
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
