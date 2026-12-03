import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.backupgms,
    pytest.mark.test_backupnowgms_validation
]
class TestBackupnowgmsValidation(unittest.TestCase):
    """
    Validation for every entries in Backupnowgms page
    author: llei
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = BackupNowGMSTab()
    
    def test_backupnowgmsValidation(self):
        self.step.genStep('Open the backup dialog directly.')
        gms_menu = Menu()
        gms_menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        invalichar1 =  genRandomChar(str_type = "alphabet",length=10)
        invalichar2 =  genRandomChar(str_type = "spec_char",length=10)
        hn = self.drive_data["hostname"][0]
        dire = self.drive_data["dire"][0]
        un = self.drive_data["username"][0]
        ps = self.drive_data["password"][0]
        
        self.step.genStep("Input some invalid values for Hostname")
        self.page.be.inputbox(ui_name=self.page.el["inputbox hostname"], section=self.page.el['text title']).set(invalichar2)
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        self.page.be.wait(60).until(self.page.be.ec.visibility_of_element_located(msg_bar.xpath))
        assert_equal(msg_bar.text, self.page.el['text hn_validation_msg'])
        
        self.step.genStep("Input error username or password, message is 'Failed to get connection: Failed to connect to the honstname'")
        un_ran = genRandomChar(str_type = "alphabet",length=6)
        ps_ran = genRandomChar(str_type = "alphabet",length=6)
        list_pr = self.page.be.select(ui_name=self.page.el["select protocol"]).options
        pt = random.choice(list_pr)
        self.page.be.select(ui_name=self.page.el["select protocol"], section=self.page.el['text title']).set(pt)
        self.page.be.inputbox(ui_name=self.page.el["inputbox hostname"], section=self.page.el['text title']).set(hn)
        self.page.be.inputbox(ui_name=self.page.el["inputbox username"], section=self.page.el['text title']).set(un_ran)
        self.page.be.inputbox(ui_name=self.page.el["inputbox password"], section=self.page.el['text title']).set(ps_ran)
        self.page.be.inputbox(ui_name=self.page.el["inputbox directory"], section=self.page.el['text title']).set(dire)
        port = self.page.be.inputbox(ui_name=self.page.el["inputbox port"], section=self.page.el['text title']).value
        self.page.be.button(ui_name=self.page.el['button test'], section=self.page.el['text title']).click()
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        self.page.be.wait(60).until(self.page.be.ec.visibility_of_element_located(msg_bar.xpath))
        if pt=='FTP':
            assert_equal(msg_bar.text, self.page.el['text un_ps_ftp_validation_msg'])
        else:
            assert_equal(msg_bar.text, self.page.el['text un_ps_scp_validation_msg'])
        
        self.step.genStep("Input error directory, message is 'Failed to get connection: Failed to connect to the honstname'")
        dire_ran = self.drive_data["dire"][0]+un_ran+'/'
        pt = random.choice(list_pr)
        self.page.be.select(ui_name=self.page.el["select protocol"], section=self.page.el['text title']).set(pt)
        self.page.be.inputbox(ui_name=self.page.el["inputbox hostname"], section=self.page.el['text title']).set(hn)
        self.page.be.inputbox(ui_name=self.page.el["inputbox username"], section=self.page.el['text title']).set(un)
        self.page.be.inputbox(ui_name=self.page.el["inputbox password"], section=self.page.el['text title']).set(ps)
        self.page.be.inputbox(ui_name=self.page.el["inputbox directory"], section=self.page.el['text title']).set(invalichar1)
        time.sleep(1.5)
        assert_equal(msg_bar.text, self.page.el['text dire_validation_msg'])
        self.page.be.inputbox(ui_name=self.page.el["inputbox directory"], section=self.page.el['text title']).set(invalichar2)
        time.sleep(1.5)
        assert_equal(msg_bar.text, self.page.el['text dire_validation_msg'])
        self.page.be.inputbox(ui_name=self.page.el["inputbox directory"], section=self.page.el['text title']).set(dire_ran)
        self.page.be.button(ui_name=self.page.el['button test'], section=self.page.el['text title']).click()
        self.page.be.wait(60).until(self.page.be.ec.visibility_of_element_located(msg_bar.xpath))
        if pt=='FTP':
            assert_equal(msg_bar.text, self.page.el['text dire_ran_ftp_validation_msg'] % (dire_ran))
        else:
            assert_equal(msg_bar.text, self.page.el['text dire_ran_scp_validation_msg'] % (dire_ran))
            
        self.step.genStep("Input error honstname or port, message is 'Failed to get connection: Failed to connect to the honstname'")
        hn_ran = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        port_ran = str(random.randint(10,99)) 
        self.page.be.inputbox(ui_name=self.page.el["inputbox hostname"], section=self.page.el['text title']).set(hn_ran)
        self.page.be.inputbox(ui_name=self.page.el["inputbox username"], section=self.page.el['text title']).set(un)
        self.page.be.inputbox(ui_name=self.page.el["inputbox password"], section=self.page.el['text title']).set(ps)
        self.page.be.inputbox(ui_name=self.page.el["inputbox directory"], section=self.page.el['text title']).set(dire)
        self.page.be.inputbox(ui_name=self.page.el["inputbox port"], section=self.page.el['text title']).set(port_ran)
        self.page.be.button(ui_name=self.page.el['button test'], section=self.page.el['text title']).click()
        self.page.be.wait(60).until(self.page.be.ec.visibility_of_element_located(msg_bar.xpath))
        if pt == 'FTP':
            assert_equal(msg_bar.text, self.page.el['text hn_port_validation_msg'] % (hn_ran,port_ran))
        else:
            assert_equal(msg_bar.text, self.page.el['text hn_port_validation_scp_msg'] % (hn_ran,port_ran))
        
    def tearDown(self):
        try:
            self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['text title']).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

