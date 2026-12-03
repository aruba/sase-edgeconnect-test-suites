import pytest
from api.common.gms_dependency import *
import copy
import re
import datetime

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.scheduledjobs,
    pytest.mark.TestScheduledJobsRefreshHistorical
]
class TestScheduledJobsRefreshHistorical(unittest.TestCase):
    """
    Sel-533:Verify correct data will be displayed when clicking "Refresh" button for 'Historical Jobs'.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_ScheduledJobsRefreshHistorical(self):
        self.step.genStep('Scheduled a "Stats Reporting" task.')
        self.rct = ReportConfTab()
        self.menu = Menu()
        self.menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
        self.name = name = genRandomChar('alphabet', 8)
        self.rct.createReport(name)
        
        self.step.genStep('Create report that will run three minutes later.')
        self.rct.be.text(ui_name=self.rct.el['text def_edit']).click(1.5)
        cur_time = self.rct.be.inputbox(ui_name=self.rct.el['inputbox widget_starting_on']).value
        time_fmt = '%d-%b-%y %H:%M'
        time_str = re.compile('(.*) \D+').match(cur_time).group(1)
        new_time = datetime.datetime.strptime(time_str, time_fmt) + datetime.timedelta(minutes=3)
        newh,newm = new_time.strftime('%H:%M').split(':')
        self.rct.be.select(ui_name=self.rct.el['select widget_hour'], num=1).set(newh)
        self.rct.be.select(ui_name=self.rct.el['select widget_hour'], num=2).set(newm)
        self.rct.be.button(ui_name=self.rct.el['button ok']).click(1.5)
        
        self.step.genStep('Clear all non-usefull optins for the report task.')
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_atc_app_bw'], section=self.rct.el['text def_application_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_atc_app_pie_chart'], section=self.rct.el['text def_application_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_tc_flows_count'], section=self.rct.el['text def_tun_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_tc_bw_util'], section=self.rct.el['text def_tun_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_tc_loss'], section=self.rct.el['text def_tun_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_tc_max_ooo_packets'], section=self.rct.el['text def_tun_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_tc_latency'], section=self.rct.el['text def_tun_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_tc_tunnels_max_bw'], section=self.rct.el['text def_tun_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_acc_bw_cost_sv'], section=self.rct.el['text def_app_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_acc_appliance_bw'], section=self.rct.el['text def_app_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_acc_bw_util'], section=self.rct.el['text def_app_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_acc_app_max_bw'], section=self.rct.el['text def_app_char']).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_acc_app_flow_count'], section=self.rct.el['text def_app_char']).set(False)
        self.rct.be.button(ui_name=self.rct.el['button def_save']).click(3)
        
        self.step.genStep('Open tab "Scheduled Jobs" to verify the report job is added and mgmt IPs is "All Appliances".')
        self.sjt = sjt = ScheduledJobsTab(False)
        self.menu.open(sjt.menu_nav[0],sjt.menu_nav[1])
        ui = sjt.tb.data([sjt.be.el['gms_scheduled_jobs']['table description'], sjt.be.el['gms_scheduled_jobs']['table appliances']], True)
        assert_true([name, 'Ecorg Systems'] in ui)
        
        self.step.genStep('Switch to "Historical Jobs" tab and verify the report job is not showed in table.')
        sjt.be.button(ui_name=sjt.el['button def_historical_jobs'], ignore_hidden=True).click(1)
        app_a = ApMgmGlobals.getAppliance()
        app_b = ApMgmGlobals.getOtherAppliance()
        mgmt_ip = '%s(%s),%s(%s)' % (app_a['mgmt_addr'], app_a['name'].upper(), app_b['mgmt_addr'], app_b['name'].upper())
        exp_entry = [name]
        tb_dt = sjt.tb.data(sjt.el['table hdr_j_des'], False)
        assert_true(exp_entry not in tb_dt)
        
        self.step.genStep('Wait for 2 minutes.')
        time.sleep(120)
        
        self.step.genStep('Verify the refresh message is "Refreshed 2 mins ago".')
        assert_true(sjt.be.text(ui_name=sjt.el['text refresh_min_msg'] % 2).is_displayed())
        
        self.step.genStep('Click on Refresh button.')
        sjt.be.button(ui_name=sjt.el['button def_refresh']).click()
        sjt.waitProgressBarInvisiable()
        
        self.step.genStep('Wait for 2 minutes.')
        time.sleep(120)
        
        self.step.genStep('Click on Refresh button.')
        sjt.be.button(ui_name=sjt.el['button def_refresh']).click()
        sjt.waitProgressBarInvisiable()
        
        self.step.genStep('Verify the report job is showed in historical table.')
        #sjt.be.select(ui_name=sjt.be.el['common_element']['select show']).set('50')
        tb_dt = sjt.tb.data(sjt.el['table hdr_j_des'], True)
        assert_true(exp_entry in tb_dt)
        
        self.step.genStep('Verify all historical jobs are recorded DB.')
        db = selHistoricalJobs()
        self.step.genInfo('Database data: %s, ui data: %s.' % (db, tb_dt))
        assert_true(assertRecordsEqual(db, tb_dt))
        
        self.step.genStep('Switch to "Scheduled Jobs" tab and verify the report task is still in the table.')
        sjt.be.button(ui_name=sjt.el['button def_scheduled_jobs'], ignore_hidden=True).click(1.5)
        ui = sjt.tb.data([sjt.be.el['gms_scheduled_jobs']['table description'], sjt.be.el['gms_scheduled_jobs']['table appliances']], True)
        assert_true([name, 'Ecorg Systems'] in ui)
    def tearDown(self):
        try:
            TabNav().switch(self.rct.menu_nav[1])
            self.rct.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
