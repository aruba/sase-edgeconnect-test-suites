import pytest
from api.common.gms_dependency import *
import time

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_smtp_settings,
    pytest.mark.skip()
]
class TestReportSmtpSettings(unittest.TestCase):
    """
    Verify the SMTP server settings
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        menu = Menu()
        menu.open(menu.el['link tabs'], menu.el['checkbox tabs_report_config'])
        time.sleep(10)#Loading reports
        self.rct = ReportConfTab()
        self.button = self.drive_data["buttons"]
        email_keys = self.drive_data["email_keys"]
        email_vals = self.drive_data["email_values"]
        for i in range(len(email_vals)):
            if email_vals[i] == 'True': email_vals[i] = True
            if email_vals[i] == 'False': email_vals[i] = False
        self.email_settings = dict(list(zip(email_keys, email_vals)))
        self.email_account = self.drive_data["email_account"][0]
        
        imap_arg = self.drive_data["email_server"]
        self.imap4 = loginIMAP(imap_arg[0], imap_arg[1], imap_arg[2])
        #Ensure there's no 'UNSEEN' mail in the mailbox
        unseen_mail_flag = searchMail(self.imap4, 'UNSEEN')
        if unseen_mail_flag:
            for mail_flag in unseen_mail_flag:
                readMail(self.imap4, mail_flag)
        
        self.exp_mail_subject = self.drive_data["test_mail"][0]
        self.exp_mail_body = self.drive_data["test_mail"][1]
            
    def test_reportSmtpSettings(self):
        self.step.genStep("Open 'SMTP server settings' dialog")
        self.rct.button(self.button[7], "click", None, 3)#SMTP server settings
        self.step.genStep("Input valid Email Settings")
        self.rct.emailSettings(self.email_settings)
        orig_settings = self.rct.emailSettings()
        self.step.genInfo("Email Settings: %s" % orig_settings)
        self.step.genStep("Input a valid email account")
        self.rct.emailSendTo(self.email_account)
        self.step.genStep("Click 'Test' button to send a test email")
        self.rct.smtpButton(self.button[8], "click")#Test
        
        self.step.genStep("Detecting new mail...")
        assert_true(hasNewMail(self.imap4))
        
        self.step.genStep("Verify the test mail 'from', 'to', 'subject' and 'body'")
        test_mail_flag = searchMail(self.imap4, 'UNSEEN')[0]
        test_mail = readMail(self.imap4, test_mail_flag)
        self.step.genInfo("From - cur: %s, exp: %s" % (test_mail['from'], self.email_settings["Email Sender"]))
        assert_true(self.email_settings["Email Sender"] in test_mail['from'])
        self.step.genInfo("To - cur: %s, exp: %s" % (test_mail['to'], self.email_account))
        assert_true(self.email_account in test_mail['to'])
        self.step.genInfo("Subject - cur: %s, exp: %s" % (test_mail['subject'], self.exp_mail_subject))
        assert_equal(test_mail['subject'], self.exp_mail_subject)
        self.step.genInfo("Body - cur: %s, exp: %s" % (test_mail['body'], self.exp_mail_body))
        assert_equal(test_mail['body'], self.exp_mail_body)
        
        self.step.genStep("Verify the email settings are saved")
        self.rct.smtpButton(self.button[2], "click")#OK
        Sel().refresh()
        time.sleep(5)
        self.rct.button(self.button[7], "click", None, 3)#SMTP server settings
        curr_settings = self.rct.emailSettings()
        self.step.genInfo("orig_settings: %s, curr_settings: %s" % (orig_settings, curr_settings))
        assert_equal(orig_settings, curr_settings)
        self.rct.smtpButton(self.button[5], "click")#Cancel

    def tearDown(self):
        try:
            Logout().logout()
            logoutIMAP(self.imap4)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
