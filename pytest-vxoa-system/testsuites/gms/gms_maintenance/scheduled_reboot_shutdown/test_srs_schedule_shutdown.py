import pytest
from api.common.gms_dependency import *
import datetime

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.scheduled_reboot_shutdown,
    pytest.mark.test_SrsScheduleShutdown
]
class TestSrsScheduleShutdown(unittest.TestCase):
    """
    sel-527: Verify the "Schedule Shut Down" works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SrsScheduleShutdown(self):
        self.step.genStep('Select all the appliances in the tree menu.')
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        groups = tree.getGroups()
        
        self.step.genStep('Click menu to open the schedule window.')
        self.srs = srs = ScheduleRS()
        menu = Menu()
        menu.open(srs.menu_nav[0], srs.menu_nav[1])
        
        self.step.genStep('Click the radio button Shut Down.')
        dlg_sec = srs.be.icon(attr=srs.el['icon schedule_dialog'], attr_partial=False).xpath
        rbx_shut = srs.be.radiobutton(ui_name=srs.el['text def_operation'], num=2, section=dlg_sec)
        rbx_shut.set(True)
        
        self.step.genStep('Verify the checkbox "%s" and "%s" are all disabled.' % (srs.el['checkbox def_switch_partition'], srs.el['checkbox def_reboot_clean']))
        assert_false(srs.be.checkbox(ui_name=srs.el['checkbox def_switch_partition'], section=dlg_sec).is_enabled())
        assert_false(srs.be.checkbox(ui_name=srs.el['checkbox def_reboot_clean'], section=dlg_sec).is_enabled())
        
        self.step.genStep('Verify button reboot is changed to shutdown.')
        assert_false(srs.be.button(ui_name=srs.el['button def_schedule_reboot'], section=dlg_sec).is_displayed())
        btn_shut = srs.be.button(ui_name=srs.el['button schedule_shutdown'], section=dlg_sec)
        assert_true(btn_shut.is_displayed())
        
        self.step.genStep('Use the default UTC time and set the tims as 54 week later.')
        time_format = '%d-%b-%y %H:%M'
        ipb_start = srs.be.inputbox(ui_name=srs.el['inputbox def_start_date'], section=dlg_sec)
        cfg_time = datetime.datetime.strptime(ipb_start.value, time_format) + datetime.timedelta(days=365)
        ref_stamp = time.mktime(cfg_time.timetuple()) + time.timezone
        cfg_str = cfg_time.strftime(time_format) + '\ue007'
        ipb_start.set(cfg_str)
        
        self.step.genStep('Input a random string to the description.')
        rdm_s = genRandomChar(length=random.randint(6, 12))
        dscp = srs.be.inputbox(ui_name=srs.el['inputbox def_description'], section=dlg_sec)
        dscp.set(rdm_s)
        
        self.step.genStep('Click button "%s", and verify the window is closed.' % srs.el['button schedule_shutdown'])
        btn_shut.click(1.5)
        assert_false(btn_shut.is_existed())
        
        self.step.genStep('Change schedule timezone to "UTC".')
        menu.open(srs.be.el['gms_main_menu']['link gms_administration'], srs.be.el['gms_main_menu']['link ga_schedule_tz'])
        srs.be.select(ui_name='', ignore_hidden=True).set('UTC')
        srs.be.button(ui_name=srs.be.el['gms_schedule_tz']['button def_save'], ignore_hidden=True).click(1)
        srs.be.button(ui_name=srs.be.el['gms_schedule_tz']['button def_close'], ignore_hidden=True).click(1)
        
        self.step.genStep('Open schedule job tab and get the table data.')
        self.report = ScheduledJobsTab()
        menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        time.sleep(10)
        tb_data = self.report.tb.data('', False)
        shut_record = [x for x in tb_data if rdm_s in x][0]
        stime = shut_record.pop(3)
        ntime = shut_record.pop(-2)
        
        self.step.genStep('Delete the shutdown job.')
        self.report.tb.delete(row=rdm_s)
        
        self.step.genStep('Verify the alarm dialog to delete job is popped out.')
        assert_true(srs.be.text(ui_name=srs.el['text alarm_title']).is_displayed())
        srs.be.button(ui_name=srs.el['button confirm_del']).click(0.5)
        
        self.step.genStep('Verify successful message for deleting the job is showed.')
        assert_true(srs.be.text(ui_name=srs.el['text success_del']).is_displayed())
        
        self.step.genStep('Verify the shutdown record is removed.')
        assert_false(shut_record in self.report.tb.data('', False))
        
        self.step.genStep('Verify data of the shutdown record are right.')
        exp_data = ['Appliance Shutdown', ','.join(groups), rdm_s, '', '']
        self.step.genInfo('Expected: %s. Actual: %s.' % (exp_data, shut_record))
        assert_equal(exp_data, shut_record)
        assert_equal(time.mktime(time.strptime(ntime, (time_format+' %Z'))), ref_stamp)
        assert_equal(time.mktime(time.strptime(stime, (time_format+' %Z'))), ref_stamp)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
