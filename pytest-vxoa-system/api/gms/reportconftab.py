from .report import TabReport
from selenium.webdriver.common.keys import Keys
from datetime import datetime, timedelta
from api.common.globals import GmsTestGlobals
import gmsCliHelper
import session
import time
import logging
logger=logging.getLogger(__name__)

class ReportConfTab(TabReport):
    """
    Load Run & Schedule Reports tab from UI
    """
    def __init__(self):
        super(ReportConfTab, self).__init__()
        self.el = self.be.el['gms_schedule_run_reports']
        self.menu_nav = [self.be.el['gms_main_menu']['link monitoring'],self.be.el['gms_main_menu']['link tabs_schedule_run_reports']]
        
    def createReport(self, name):
        """
        Create report with defined name.
        """
        self.be.button(ui_name=self.el['button def_new_report']).click(1)
        self.be.inputbox(ui_name=self.el['inputbox report_name']).set(name)
        self.be.button(ui_name=self.el['button def_save'], section=self.el['section create_report_dlg']).click(1)
        self.waitWaitingDialogInvisiable()
    
    def deleteReports(self, names=None):
        """
        Delete specific report(s).
        """
        if names:
            if not isinstance(names, list): names = names.split()
        else:
            names = self.be.select(ui_name=self.el['select def_reports']).options
            if self.el['text report_def'] in names: names.remove(self.el['text report_def'])
        for name in names:
            self.be.select(ui_name=self.el['select def_reports']).set(name)
            self.be.button(ui_name=self.el['button def_del_report']).click(1)
            self.be.button(ui_name=self.el['button delete']).click(1)
            self.waitWaitingDialogInvisiable()
        
    def currentReport(self, value=None):
        """
        Set or get current report
        value: report name; None: do nothing
        return: Currently selected report
        """
        loc = self.be.select(ui_name=self.el['select def_reports'])
        if value != None: loc.set(value)
        return loc.value
    
    def getReportList(self):
        """
        Get reports from the drop-down list
        return: a list of reports
        """
        return self.be.select(ui_name=self.el['select def_reports']).options
    
    def dailyReport(self, operation=None):
        """
        Select/Deselect "Daily Report" checkbox
        operation: True/False; None: do nothing
        return: True/False
        """
        loc = self.be.checkbox(ui_name=self.el['checkbox daily'], num=1)
        if operation != None: loc.set(operation)
        return loc.value
    
    def hourlyReport(self, operation=None):
        """
        Select/Deselect "Hourly Report" checkbox
        operation: True/False; None: do nothing
        return: True/False
        """
        loc = self.be.checkbox(ui_name=self.el['checkbox hourly'], num=2)
        if operation != None: loc.set(operation)
        return loc.value
        
    def minuteReport(self, operation=None):
        """
        Select/Deselect "Minute Report" checkbox
        operation: True/False; None: do nothing
        return: True/False
        """
        loc = self.be.checkbox(ui_name=self.el['checkbox minutely'], num=3)
        if operation != None: loc.set(operation)
        return loc.value
        
    def elementSavedMsg(self, msg):
        """
        Is saved message dispalyed
        return: True/False
        """
        msg_bar = self.be.icon(attr=self.be.el['common_element']['icon global_msg']).xpath
        return self.be.wait(10, 0.1).until(self.be.ec.text_to_be_present_in_element(msg_bar, msg))
        
    def setStartTime(self, mins=3):
        """
        Set "Starting" field with a value 'mins' minutes later than current GMS time.
        """
        time_fmt_raw = '%Y-%m-%d %H:%M:%S'
        time_fmt_set = '%Y-%m-%d %H:%M'
        time_fmt_tb = '%d %b %Y %H:%M'
        cmd_date_utc = 'date --utc +"%s"' % time_fmt_raw
        cmd_date_local = 'date +"%s"' % time_fmt_raw
        sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        gms_session = gmsCliHelper.createGmsCliSession()
        sel_local_time = datetime.strptime(sel_session.execute(cmd_date_local), time_fmt_raw)
        sel_utc_time = datetime.strptime(sel_session.execute(cmd_date_utc), time_fmt_raw)
        gms_local_time = datetime.strptime(gms_session.execute(cmd_date_local), time_fmt_raw)
        gms_utc_time = datetime.strptime(gms_session.execute(cmd_date_utc), time_fmt_raw)
        delta = abs(gms_utc_time - sel_utc_time)
        if gms_utc_time > sel_utc_time:
            #exp_time = gms_local_time + timedelta(minutes=mins)
            exp_time_str = datetime.strftime(sel_local_time + delta + timedelta(minutes=mins), time_fmt_tb)
            set_time_str = datetime.strftime(sel_local_time + delta + timedelta(minutes=mins), time_fmt_set)
        else:
            #exp_time = gms_local_time + delta + timedelta(minutes=mins)
            exp_time_str = datetime.strftime(sel_local_time + timedelta(minutes=mins), time_fmt_tb)
            set_time_str = datetime.strftime(sel_local_time + timedelta(minutes=mins), time_fmt_set)
        self.be.inputbox(ui_name=self.el['inputbox def_starting']).set(set_time_str)
        sel_session.close()
        gms_session.close()
        return [exp_time_str, set_time_str]
        
    def getSelectedAppliances(self):
        """
        Get content from "Selected Appliances" text box
        return: a list of appliances
        """
        apps = self.be.icon(attr=self.el['icon app_box']).text
        if apps == 'All Appliances': apps = []
        else: apps = apps.split('\n')
        return apps
    
    def openReportsView(self):
        """
        Click "View Reports" link to open another window
        """
        self.ui.keyDown(Keys.SHIFT)
        self.ui.getLocator("report_link_view").click()
        self.ui.keyUp(Keys.SHIFT)
    
    def getAllReports(self):
        """
        Get all reports from "webreports" repository
        return: a list of reports
        """
        locs = self.ui.getLocatorsBy("xpath", "//a")
        reports = [x.text for x in locs]
        return [x for x in reports if x.endswith(("pdf", "zip"))]
