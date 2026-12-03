import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.logsettings,
    pytest.mark.TestMonitorLogSettings,
    pytest.mark.monitoruser
]
class TestMonitorLogSettings(unittest.TestCase):
    """
    Verify web 'Log Settings' works well in monitor mode. 
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        user_name = self.drive_data['monitor_account'][0]
        passwd = self.drive_data['monitor_account'][1]
        assert_true(Login().login(user_name, passwd))
    
    def test_monitorLogSettings(self):
        self.step.genStep('Verify the default view is right.')
        als = SupportLogSetting()
        els_list = []
        els_list.append([als.be.dict_filter(als.ens, ['button']), None])
        els_list.append([als.be.dict_filter(als.ens, ['text title', 'log_set', 'log_cfg']), als.be.icon(attr=als.ens['section log_section_cfg']).xpath])
        els_list.append([als.be.dict_filter(als.ens, ['log_fac']), als.be.icon(attr=als.ens['section log_section_fac']).xpath])
        els_list.append([als.be.dict_filter(als.ens, ['log_receiver']), als.be.icon(attr=als.ens['section log_section_receiver']).xpath])
        for sec in els_list:
            for key, val in list(sec[0].items()):
                assert_true(als.be.auto_detect(element_type=key, ui_name=val, section=sec[1]).is_displayed())
        
        self.step.genStep('Verify buttons "Apply" and "Cancel" are disabled.')
        min_level = als.be.select(ui_name=als.ens['text log_cfg_min_level'])
        max_size = als.be.inputbox(ui_name=als.ens['text log_cfg_max_size'])
        keep_num = als.be.inputbox(ui_name=als.ens['text log_cfg_keep_num'])
        fac_sys = als.be.select(ui_name=als.ens['text log_fac_system'])
        fac_audit = als.be.select(ui_name=als.ens['text log_fac_audit'])
        fac_flow = als.be.select(ui_name=als.ens['text log_fac_flow'])
        btn_add = als.be.button(ui_name=als.ens['button def_add'])
        btn_apply = als.be.button(ui_name=als.ens['button apply'])
        btn_cancel = als.be.button(ui_name=als.ens['button cancel'])
        assert_false(btn_apply.is_enabled())
        assert_false(btn_cancel.is_enabled())
        
        self.step.genStep('Verify button "Add" is enabled.')
        assert_true(btn_add.is_enabled())
        
        self.step.genStep('Get current configuration.')
        rcvrs_exist = als.tb.data()
        org_cfg = []
        for elmt in [min_level, max_size, keep_num, fac_sys, fac_audit, fac_flow]:
            org_cfg.append(elmt.value)
        self.step.genInfo('Current value is %s' % org_cfg)
        
        self.step.genStep('Change all the log settings randomly.')
        level = random.choice(min_level.options)
        min_level.set(level)
        size = random.randint(int(self.drive_data['size_range'][0]), int(self.drive_data['size_range'][1]))
        max_size.set(size)
        num = random.randint(int(self.drive_data['file_num_range'][0]), int(self.drive_data['file_num_range'][1]))
        keep_num.set(num)
        fac_sys.set(random.choice(fac_sys.options))
        fac_audit.set(random.choice(fac_audit.options))
        fac_flow.set(random.choice(fac_flow.options))
        
        self.step.genStep('Add a remote log receiver.')
        receiver_ip = genIpAddr()[0]
        btn_add.click()
        als.tb.set(value={als.ens['table hdr_rcv']:receiver_ip})
        
        self.step.genStep('Verify buttons "Apply" and "Cancel" are enabled.')
        assert_true(btn_apply.is_enabled())
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Apply and verify the error message is right.')
        btn_apply.click(interval=2)
        assert_true(als.be.text(ui_name=als.ens['text err_msg_wrong_privilege']).is_displayed())
        
        self.step.genStep('Verify buttons "Apply" and "Cancel" are enabled.')
        assert_true(btn_apply.is_enabled())
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Click cancel.')
        btn_cancel.click()
        
        self.step.genStep('Verify all the configuration is restored.')
        now_cfg = []
        for elmt in [min_level, max_size, keep_num, fac_sys, fac_audit, fac_flow]:
            now_cfg.append(elmt.value)
        assert_equal(org_cfg, now_cfg)
        assert_true(assertRecordsEqual(rcvrs_exist, als.tb.data()))
        
        self.step.genStep('Refresh the page.')
        Sel().refresh()
        
        self.step.genStep('Verify all the configuration are not changed.')
        now_cfg = [als.be.select(ui_name=als.ens['text log_cfg_min_level']).value, als.be.inputbox(ui_name=als.ens['text log_cfg_max_size']).value, \
                    als.be.inputbox(ui_name=als.ens['text log_cfg_keep_num']).value, als.be.select(ui_name=als.ens['text log_fac_system']).value, \
                    als.be.select(ui_name=als.ens['text log_fac_audit']).value, als.be.select(ui_name=als.ens['text log_fac_flow']).value]
        assert_equal(org_cfg, now_cfg)
        assert_true(assertRecordsEqual(rcvrs_exist, als.tb.data()))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
