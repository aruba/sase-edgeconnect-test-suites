import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.logsettings,
    pytest.mark.TestApplyLogSettings
]
class TestApplyLogSettings(unittest.TestCase):
    """
    Verify log settings can be applied successfully.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_ApplyLogSettings(self):
        self.als = als = SupportLogSetting()
        min_level = als.be.select(ui_name=als.ens['text log_cfg_min_level'])
        max_size = als.be.inputbox(ui_name=als.ens['text log_cfg_max_size'])
        keep_num = als.be.inputbox(ui_name=als.ens['text log_cfg_keep_num'])
        fac_sys = als.be.select(ui_name=als.ens['text log_fac_system'], num=2)
        fac_audit = als.be.select(ui_name=als.ens['text log_fac_audit'])
        fac_flow = als.be.select(ui_name=als.ens['text log_fac_flow'])
        btn_add = als.be.button(ui_name=als.ens['button def_add'])
        btn_apply = als.be.button(ui_name=als.ens['button apply'])
        btn_cancel = als.be.button(ui_name=als.ens['button cancel'])
        self.org_cfg = als.getCfgShown()
        cls_col = self.drive_data['receiver_close_icon_col']
        rcvrs_exist = als.tb.data(columns='', included=False)
        
        self.step.genStep('Change all the log settings randomly.')
        cfg_set = {}
        level = random.choice(min_level.options)
        cfg_set.update({'min_priority': level})
        min_level.set(level)
        size = random.randint(int(self.drive_data['size_range'][0]), int(self.drive_data['size_range'][1]))
        cfg_set.update({'threshold_size': size})
        max_size.set(size)
        num = random.randint(int(self.drive_data['file_num_range'][0]), int(self.drive_data['file_num_range'][1]))
        cfg_set.update({'keep_number': num})
        keep_num.set(num)
        fac_sys_opt = random.choice(fac_sys.options)
        cfg_set.update({'system': fac_sys_opt})
        fac_sys.set(fac_sys_opt)
        fac_audit_opt = random.choice(fac_audit.options)
        cfg_set.update({'auditlog': fac_audit_opt})
        fac_audit.set(fac_audit_opt)
        fac_flow_opt = random.choice(fac_flow.options)
        cfg_set.update({'flow': fac_flow_opt})
        fac_flow.set(fac_flow_opt)
        
        self.step.genStep('Add a remote log receiver.')
        self.rcvr_ip = receiver_ip = genIpAddr()[0]
        btn_add.click()
        als.tb.set(value={als.ens['table hdr_rcv']: receiver_ip})
        rcvrs_set = [receiver_ip, 'None', 'all']
        rcvrs_exist.append(rcvrs_set)
        
        self.step.genStep('Verify all the buttons are enabled.')
        assert_true(btn_apply.is_enabled())
        assert_true(btn_cancel.is_enabled())
        assert_true(btn_add.is_enabled())
        
        self.step.genStep('Apply the configuration.')
        btn_apply.click(interval=2)
        
        self.step.genStep('Verify an successful message is popped out.')
        assert_true(als.be.text(ui_name=als.ens['text success_msg']).is_displayed())
        
        self.step.genStep('Verify the GUI page shows correct configuration.')
        cfg_shown = als.getCfgShown()
        assert_equal(cfg_set, cfg_shown)
        rcvrs_shown = als.tb.data(columns='', included=False)
        assert_true(assertRecordsEqual(rcvrs_exist, rcvrs_shown))
        
        
        self.step.genStep('Verify buttons "Apply" and "Cancel" are disabled.')
        assert_false(btn_apply.is_enabled())
        assert_false(btn_cancel.is_enabled())
        
        self.step.genStep('Verify button "Add" is enabled.')
        assert_true(btn_add.is_enabled())
        
        self.step.genStep('Refresh this page.')
        Sel().refresh()
        
        self.step.genStep('Verify the GUI page shows correct configuration.')
        cfg_shown = als.getCfgShown()
        assert_equal(cfg_set, cfg_shown)
        rcvrs_shown = als.tb.data(columns='', included=False)
        assert_true(assertRecordsEqual(rcvrs_exist, rcvrs_shown))
        
        self.step.genStep('Get the configuration by REST URL.')
        cfg_rest = applianceGet(RestURL.LOGGING_CONFIG)
        cfg_rest.update({'threshold_size': cfg_rest['threshold_size']/1024/1024})
        rcvrs_rest = als.getLogReceiverThrURL()
        
        self.step.genStep('Verify the configuration are right.')
        assert_equal(cfg_set, cfg_rest)
        assert_true(assertRecordsEqual(rcvrs_exist, rcvrs_rest))
        
    def tearDown(self):
        try:
            self.step.genStep('Restore the configuration.')
            self.als.setLogCfg(self.org_cfg)
            self.als.delLogReceiver(self.rcvr_ip)
            self.als.be.button(ui_name=self.als.ens['button apply']).click(interval=2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
