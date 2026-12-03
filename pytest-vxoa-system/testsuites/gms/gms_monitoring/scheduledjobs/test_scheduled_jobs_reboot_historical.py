import pytest
from api.common.gms_dependency import *
import datetime

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.scheduledjobs,
    pytest.mark.TestScheduledJobsRebootHistorical
]
class TestScheduledJobsRebootHistorical(unittest.TestCase):
    """
    Sel-675:Verify a job which had been executed can added to table "Historical Jobs".
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.sp = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(self.sp)
        
    def test_ScheduledJobsRebootHistorical(self):
        self.step.genStep('Select all appliances')
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        groups = tree.getGroups()
        
        self.step.genStep('Create a scheduled job A to reboot all appliances one week later.')
        self.srs = srs = ScheduleRS()
        self.menu = menu = Menu()
        menu.open(srs.menu_nav[0], srs.menu_nav[1])
        dlg_sec = srs.be.icon(attr=srs.el['icon schedule_dialog'], attr_partial=False).xpath
        ipb_start = srs.be.inputbox(ui_name=srs.el['inputbox def_start_date'], section=dlg_sec)
        time_format = '%d-%b-%y %H:%M'
        format_showed = '%d %b %Y %H:%M'
        cfg_time1 = datetime.datetime.strptime(ipb_start.value, time_format) + datetime.timedelta(days=7)
        cfg_str1 = cfg_time1.strftime(time_format)
        cfg_show1 = cfg_time1.strftime(format_showed)
        ipb_start.set(cfg_str1 + '\ue007')
        self.rdm_s1 = rdm_s1 = genRandomChar(length=random.randint(6, 12))
        srs.be.inputbox(ui_name=srs.el['inputbox def_description'], section=dlg_sec).set(rdm_s1)
        srs.be.button(ui_name=srs.el['button def_schedule_reboot'], section=dlg_sec).click(0.5)
        
        self.step.genStep('Select one appliance in the tree menu.')
        tree.disselect(tree.el['link tree_root'])
        tree.select('%s (%s)' % (self.sp['mgmt_addr'], self.sp['name'].upper()))
        
        self.step.genStep('Create a scheduled job B to reboot a appliance 3 minutes later.')
        menu.open(srs.menu_nav[0], srs.menu_nav[1])
        dlg_sec = srs.be.icon(attr=srs.el['icon schedule_dialog'], attr_partial=False).xpath
        ipb_start = srs.be.inputbox(ui_name=srs.el['inputbox def_start_date'], section=dlg_sec)
        cfg_time2 = datetime.datetime.strptime(ipb_start.value, time_format) + datetime.timedelta(minutes=3)
        cfg_str2 = cfg_time2.strftime(time_format)
        cfg_show2 = cfg_time2.strftime(format_showed)
        ipb_start.set(cfg_str2 + '\ue007')
        self.rdm_s2 = rdm_s2 = genRandomChar(length=random.randint(6, 12))
        srs.be.inputbox(ui_name=srs.el['inputbox def_description'], section=dlg_sec).set(rdm_s2)
        srs.be.button(ui_name=srs.el['button def_schedule_reboot'], section=dlg_sec).click(0.5)
        
        self.step.genStep('Open table of scheduled jobs.')
        sjt = ScheduledJobsTab(True)
        self.menu.open(sjt.menu_nav[0],sjt.menu_nav[1])
        
        self.step.genStep('Verify data of the two jobs is right.')
        mgmt_ip = '%s(%s)' % (self.sp['mgmt_addr'], self.sp['name'].upper())
        r1_dt = [sjt.el['text job_name_rb'], ','.join(groups), rdm_s1]
        r2_dt = [sjt.el['text job_name_rb'], mgmt_ip, rdm_s2]
        ui = sjt.tb.data([sjt.el['table job'], sjt.el['table appliances'], sjt.el['table description']], True)
        assert_true(r1_dt in ui)
        assert_true(r2_dt in ui)
        
        self.step.genStep('Wait appliances are rebooted successfully.')
        assert_true(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=240))
        time.sleep(60)
        
        self.step.genStep('Verify job A is still in table of scheduled job and job B is not.')
        sjt.be.button(ui_name=sjt.el['button def_refresh']).click()
        sjt.waitProgressBarInvisiable()
        ui = sjt.tb.data([sjt.el['table job'], sjt.el['table appliances'], sjt.el['table description']], True)
        assert_true(r1_dt in ui)
        assert_true(r2_dt not in ui)
        
        self.step.genStep('Switch to "Historical Jobs" tab and verify job B is in the table')
        sjt = ScheduledJobsTab(False)
        sjt.be.button(ui_name=sjt.el['button def_historical_jobs'], ignore_hidden=True).click(1)
        sjt.waitProgressBarInvisiable()
        r1_dt = [sjt.el['text job_name_rb'], mgmt_ip, rdm_s2, sjt.el['text job_complete']]
        tb_dt = sjt.tb.data([sjt.el['table hj_job'], sjt.el['table hdr_hj_app'], sjt.el['table hdr_j_des'], sjt.el['table hdr_hj_status']], True)
        assert_true(r1_dt in tb_dt)
        
    def tearDown(self):
        try:
            self.step.genStep('Delete the reboot jobs.')
            sjt = ScheduledJobsTab(False)
            self.menu.open(sjt.menu_nav[0],sjt.menu_nav[1])
            sjt.be.button(ui_name=sjt.el['button def_scheduled_jobs'], ignore_hidden=True).click(1)
            sjt.tb.delete(self.rdm_s1)
            sjt.be.button(ui_name=sjt.el['button cfm_del'], ignore_hidden=True).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
