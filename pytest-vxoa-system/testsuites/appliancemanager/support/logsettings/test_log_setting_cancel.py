import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.logsettings,
    pytest.mark.TestCancelLogSettings
]
class TestCancelLogSettings(unittest.TestCase):
    """
    Verify function of button "Cancel" works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_CancelLogSettings(self):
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
        self.cfg_org = als.getCfgShown()
        cls_col = self.drive_data['receiver_close_icon_col']
        rcvrs_exist = als.tb.data('', included=False)
        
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
        als.tb.set(value={als.ens['table hdr_rcv']:receiver_ip})
        
        self.step.genStep('Verify the statuts of button "Cancel" is enabled.')
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Click "Cancel" and verify the configuration is canceled.')
        btn_cancel.click()
        cfg_shown = als.getCfgShown()
        rcvrs_shown = als.tb.data('', included=False)
        assert_equal(self.cfg_org, cfg_shown)
        assert_true(assertRecordsEqual(rcvrs_exist, rcvrs_shown))
        
        self.step.genStep('Verify button "Cancel" is disabled.')
        assert_false(btn_cancel.is_enabled())
        
        self.step.genStep('Change all the values randomly and add a correct log receiver.')
        als.setLogCfg(cfg_set)
        btn_add.click()
        als.tb.set(value={als.ens['table hdr_rcv']:receiver_ip})
        rcvrs_set = [receiver_ip, 'None', 'all']
        rcvrs_exist.append(rcvrs_set)
        
        self.step.genStep('Apply it and verify the status of button "Cancel" is disabled.')
        btn_apply.click(interval=2)
        assert_false(btn_cancel.is_enabled())
        
        self.step.genStep('Change all the values randomly and add another log receiver.')
        for elmt in [min_level, fac_sys, fac_audit, fac_flow]:
            elmt.set(random.choice(elmt.options))
        size = random.randint(int(self.drive_data['size_range'][0]), int(self.drive_data['size_range'][1]))
        max_size.set(size)
        num = random.randint(int(self.drive_data['file_num_range'][0]), int(self.drive_data['file_num_range'][1]))
        keep_num.set(num)
        time.sleep(3)
        btn_add.click()
        als.tb.set(value={als.ens['table hdr_rcv']:genIpAddr()[0]})
        
        self.step.genStep('Verify the button "Cancel" is enabled.')
        assert_true(btn_cancel.is_enabled())
        
        self.step.genStep('Click "Cancel" and verify the configuration is canceled.')
        btn_cancel.click(2)
        cfg_shown = als.getCfgShown()
        rcvrs_shown = als.tb.data('', included=False)
        assert_equal(cfg_set, cfg_shown)
        assert_true(assertRecordsEqual(rcvrs_exist, rcvrs_shown))
        
    def tearDown(self):
        try:
            self.step.genStep('Restore the configuration.')
            self.als.setLogCfg(self.cfg_org)
            self.als.delLogReceiver(self.rcvr_ip)
            self.als.be.button(ui_name=self.als.ens['button apply']).click(interval=2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
