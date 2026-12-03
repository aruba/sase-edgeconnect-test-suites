import pytest
from api.common.gms_dependency import *
import UpgradeAppliance
import datetime

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.scheduled_reboot_shutdown,
    pytest.mark.test_SrsScheduleReboot,
    pytest.mark.sanity_test
]
class TestSrsScheduleReboot(unittest.TestCase):
    """
    sel-526:Verify the "Schedule Reboot" works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.sp = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(self.sp)
        self.tb = GmsTestGlobals.getTestbed().name
    
    def __partition(self):
        result = {}
        dbdata = applianceGet(RestURL.SOFTWARE_VERSIONS)
        for data in dbdata:
            if data['active']: result['active'] = [data['partition'], data['build_version']]
            else: result['not_active'] = [data['partition'], data['build_version']]
        self.step.genInfo("Current partition info - %s" % result)
        return result
    
    def test_SrsScheduleReboot(self):
        self.step.genStep('Select all the appliances in the tree menu.')
        time.sleep(3)
        tree = DynaTree()
        sel_app = "%s (%s)" % (self.sp['mgmt_addr'], self.sp['name'].upper())
        tree.select(sel_app)
        self.par_pre = self.__partition()
        
        self.step.genStep('Click menu to open the schedule window.')
        self.srs = srs = ScheduleRS()
        self.menu = menu = Menu()
        menu.open(srs.menu_nav[0], srs.menu_nav[1])
        
        self.step.genStep('Verify the checkbox "%s" and "%s" are enabled.' % (srs.el['checkbox def_switch_partition'], srs.el['checkbox def_reboot_clean']))
        dlg_sec = srs.be.icon(attr=srs.el['icon schedule_dialog'], attr_partial=False).xpath
        assert_true(srs.be.checkbox(ui_name=srs.el['checkbox def_switch_partition'], section=dlg_sec).is_enabled())
        ckb_rc = srs.be.checkbox(ui_name=srs.el['checkbox def_reboot_clean'], section=dlg_sec)
        assert_true(ckb_rc.is_enabled())
        
        self.step.genStep('Select option "%s".' % srs.el['checkbox def_reboot_clean'])
        ckb_rc.set(True)
        
        self.step.genStep('Use the default UTC time and set the tims as 3 minutes later.')
        time_format = '%d-%b-%y %H:%M'
        ipb_start = srs.be.inputbox(ui_name=srs.el['inputbox def_start_date'], section=dlg_sec)
        cfg_time = datetime.timedelta(minutes=3) + datetime.datetime.strptime(ipb_start.value, time_format)
        ref_stamp = time.mktime(cfg_time.timetuple()) + time.timezone
        cfg_str = cfg_time.strftime(time_format) + '\ue007'
        ipb_start.set(cfg_str)
        
        self.step.genStep('Input a random string to the description.')
        rdm_s = genRandomChar(length=random.randint(6, 12))
        dscp = srs.be.inputbox(ui_name=srs.el['inputbox def_description'], section=dlg_sec)
        dscp.set(rdm_s)
        
        self.step.genStep('Click button reboot and verify the schedule window is concealed.')
        btn_reboot = srs.be.button(ui_name=srs.el['button def_schedule_reboot'], section=dlg_sec)
        btn_reboot.click(8)
        assert_false(btn_reboot.is_existed())
        
        self.step.genStep('Change schedule timezone to "UTC".')
        menu.open(srs.be.el['gms_main_menu']['link gms_administration'], srs.be.el['gms_main_menu']['link ga_schedule_tz'])
        srs.be.select(ui_name='', ignore_hidden=True).set('UTC')
        btn_save = srs.be.button(ui_name=srs.be.el['gms_schedule_tz']['button def_save'], ignore_hidden=True)
        if btn_save.is_enabled():
            btn_save.click(1)
        else:
            srs.be.button(ui_name=srs.be.el['gms_schedule_tz']['button def_close'], ignore_hidden=True).click(2)
        
        self.step.genStep('Open schedule job tab and get the table data.')
        self.report = ScheduledJobsTab()
        menu = Menu()
        menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        time.sleep(2)
        tb_data = self.report.tb.data('', False)
        reboot_record = [x for x in tb_data if rdm_s in x][0]
        stime = reboot_record.pop(3)
        ntime = reboot_record.pop(-2)
        
        self.step.genStep('Verify data of the reboot record is right.')
        exp_data = ['Appliance Reboot', sel_app.replace(' ', ''), rdm_s, '', '']
        self.step.genInfo('Expected: %s. Actual: %s.' % (exp_data, reboot_record))
        assert_equal(exp_data, reboot_record)
        assert_equal(time.mktime(time.strptime(ntime, (time_format+' %Z'))), ref_stamp)
        assert_equal(time.mktime(time.strptime(stime, (time_format+' %Z'))), ref_stamp)
        
        self.step.genStep('Wait three minutes to verify the appliance is rebooting.')
        assert_true(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=240))
        time.sleep(60)
        
        self.step.genStep('Verify the reboot record is removed.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click(1)
        reboot_record = reboot_record[1:4]
        assert_false(reboot_record in self.report.tb.data([self.report.el['table job'], self.report.el['table appliances'], self.report.el['table description']], True))
        
        self.step.genStep('Verify the partition is not switched.')
        time.sleep(45)
        par_aft = self.__partition()
        assert_equal(self.par_pre['active'], par_aft['active'])
        
        self.step.genStep('Open schedule reboot window and select option "%s".' % srs.el['checkbox def_switch_partition'])
        menu.open(srs.menu_nav[0], srs.menu_nav[1])
        dlg_sec = srs.be.icon(attr=srs.el['icon schedule_dialog'], attr_partial=False).xpath
        srs.be.checkbox(ui_name=srs.el['checkbox def_switch_partition'], section=dlg_sec).set(True)
        
        self.step.genStep('Use the default UTC time and set the tims as 2 minutes later.')
        ipb_start = srs.be.inputbox(ui_name=srs.el['inputbox def_start_date'], section=dlg_sec)
        cfg_time = datetime.timedelta(minutes=3) + datetime.datetime.strptime(ipb_start.value, time_format)
        
        cfg_str = cfg_time.strftime(time_format) + '\ue007'
        ipb_start.set(cfg_str)
        
        self.step.genStep('Click reboot button and verify the appliance is rebooting.')
        srs.be.button(ui_name=srs.el['button def_schedule_reboot'], section=dlg_sec).click(0.5)
        assert_true(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=240))
        
        self.step.genStep('Verify the partition is switched.')
        time.sleep(120)
        par_aft = self.__partition()
        assert_not_equal(self.par_pre['active'], par_aft['active'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            if self.par_pre['active'] != self.__partition()['active']:
                UpgradeAppliance.main(['', '-t', self.tb, '-b', self.par_pre['active'][1]])
                time.sleep(300)
            self.spsession.close()
            Sel().quit()
