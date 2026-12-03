import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals
import datetime
import time, re

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_generate_send_mail,
    pytest.mark.skip()
]
class TestReportGenerateSendMail(unittest.TestCase):
    """
    Verify the reports can be generated and sent to the email recipients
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
        
        self.rct.button(self.button[7], "click", None, 3)#SMTP server settings
        self.rct.emailSettings(self.email_settings)
        self.rct.smtpButton(self.button[2], "click")#OK
        
        self.newreport = genRandomChar('alphabet', 8)
        self.rct.button(self.button[0], "click")#New Report
        self.rct.newReport(self.newreport)
        self.rct.newRepButton(self.button[4], "click")#Save
        self.rct.currentReport(self.newreport)
        
        self.tree = DynaTree()
        self.root = self.drive_data["tree_root"][0]
        self.tree.select(self.root)
        self.rct.button(self.button[3], "click")#Use Tree Selection
        self.sps = self.tree.getAppliances()

        self.generate_msg = self.newreport + self.drive_data["generate_msg"][0]
        self.exp_subject = "Stats Report: " + self.newreport + " (speak.local)"
        self.gms_info = getGmsRestSession(GmsRestURL.GMSSERVER_INFO)
        self.exp_gms_ver = self.gms_info["release"]
        self.exp_gms_ip = self.gms_info["host"]
        self.exp_rep_name = "Report name: " + self.newreport
        self.exp_element_a = "NX " + self.sps[0]
        self.exp_element_b = "NX " + self.sps[1]
        self.exp_number = "Number of appliances: " + str(len(self.sps))
        self.ver = ApMgmGlobals().getApVer()
        self.exp_spa_ver = self.sps[0] + ", " + self.ver
        self.exp_spb_ver = self.sps[1] + ", " + self.ver
    
    def __waitGenRepComplete(self, loops=120, interval=5):
        """
        Wait for report generating completed
        """
        for i in range(loops):
            if not self.rct.checkElementsDisplayed(["report_status_dialog"]):
                break
            time.sleep(interval)
    
    def test_reportGenerateSendMail(self):
        self.step.genStep("Select checkboxes 'Daily Report', 'Hourly Report', 'Minute Report'")
        self.rct.dailyReport(True)
        self.rct.hourlyReport(True)
        self.rct.minuteReport(True)
        self.step.genStep("Input email recipients: %s" % self.email_account)
        self.rct.emailRecipients(self.email_account)
        self.step.genStep("Click 'Save', 'Run Now' buttons to generate and send report")
        self.rct.button(self.button[4], "click", None, 8)#Save
        self.rct.button(self.button[6], "click")#Run Now
        generate_convert_time = datetime.datetime.strptime(getGmsRestSession(GmsRestURL.GMSSERVER_INFO)['time'], self.drive_data["time_format"][1])
        self.__waitGenRepComplete()
        assert_true(self.rct.elementSavedMsg(self.generate_msg))
        
        self.step.genStep("Detecting new mail...")
        assert_true(hasNewMail(self.imap4))
        report_mail_flag = searchMail(self.imap4, 'UNSEEN')[0]
        report_mail = readMail(self.imap4, report_mail_flag)
        
        self.step.genStep("Verify email 'From', 'Subject', 'To', 'Body' are correct")
        self.step.genInfo("From - exp: %s in cur: %s" % (self.email_settings["Email Sender"], report_mail['from']))
        assert_true(self.email_settings["Email Sender"] in report_mail['from'])
        self.step.genInfo("Subject - cur: %s, exp: %s" % (report_mail['subject'], self.exp_subject))
        assert_equal(report_mail['subject'], self.exp_subject)
        self.step.genInfo("To - exp: %s in cur: %s" % (self.email_account, report_mail['to']))
        assert_true(self.email_account in report_mail['to'])
        self.step.genInfo("Body - exp: %s, %s, %s, %s, %s, %s, %s, %s in cur: %s" % (self.exp_gms_ver, self.exp_gms_ip, self.exp_rep_name, 
                        self.exp_element_a, self.exp_element_b, self.exp_number, self.exp_spa_ver, self.exp_spb_ver, report_mail['body']))
        assert_true(self.exp_gms_ver in report_mail['body'])
        assert_true(self.exp_gms_ip in report_mail['body'])
        assert_true(self.exp_rep_name in report_mail['body'])
        assert_true(self.exp_element_a in report_mail['body'])
        assert_true(self.exp_element_b in report_mail['body'])
        assert_true(self.exp_number in report_mail['body'])
        assert_true(self.exp_spa_ver in report_mail['body'])
        assert_true(self.exp_spb_ver in report_mail['body'])
        
        self.step.genStep("Verify email attachments name are correct")
        self.step.genInfo("3 reports should be attached")
        assert_equal(len(report_mail['attachment']), 3)
        report_time = re.findall(r'.*?-.*?-', report_mail['attachment'][0])[0]
        report_convert_time = datetime.datetime.strptime(report_time, self.drive_data["time_format"][2])
        assert_true(abs(report_convert_time - generate_convert_time) < datetime.timedelta(seconds=10))
        assert_true(report_time + "Minutes-" + self.newreport + ".pdf" in report_mail['attachment'])
        assert_true(report_time + "Hourly-" + self.newreport + ".pdf" in report_mail['attachment'])
        assert_true(report_time + "Daily-" + self.newreport + ".pdf" in report_mail['attachment'])
        
        self.step.genStep("Click 'View Reports' link to open reports repository")
        conf_window = Sel().getCurrentWindow()
        self.rct.openReportsView()
        view_window = Sel().getAllWindows()[-1]
        Sel().switchWindow(view_window)
        all_reports = self.rct.getAllReports()
        Sel().closeCurrentWindow()
        Sel().switchWindow(conf_window)
        self.step.genStep("Verify the attached reports are generated in the repository")
        for attc in report_mail['attachment']:
            self.step.genInfo("Attachment: %s" % attc)
            assert_true(attc in all_reports)
        self.step.genStep("Verify the rawdata zip file is generated in the repository")
        assert_true(report_time + "rawdata-" + self.newreport + ".zip" in all_reports)

    def tearDown(self):
        try:
            self.rct.button(self.button[1], "click", None, 2)#Delete Report
            self.rct.button(self.button[9], "click", None, 7)#Delete
            Logout().logout()
            logoutIMAP(self.imap4)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
