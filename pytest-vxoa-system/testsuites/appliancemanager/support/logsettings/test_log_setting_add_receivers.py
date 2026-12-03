import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.logsettings,
    pytest.mark.TestLogSettingsAddReceivers
]
class TestLogSettingsAddReceivers(unittest.TestCase):
    """
    Verify log receiver can be added and deleted successfully.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_LogSettingsAddReceivers(self):
        self.als = als = SupportLogSetting()
        min_level = als.be.select(ui_name=als.ens['text log_cfg_min_level'])
        max_size = als.be.inputbox(ui_name=als.ens['text log_cfg_max_size'])
        keep_num = als.be.inputbox(ui_name=als.ens['text log_cfg_keep_num'])
        fac_sys = als.be.select(ui_name=als.ens['text log_fac_system'])
        fac_audit = als.be.select(ui_name=als.ens['text log_fac_audit'])
        fac_flow = als.be.select(ui_name=als.ens['text log_fac_flow'])
        btn_add = als.be.button(ui_name=als.ens['button def_add'])
        btn_apply = als.be.button(ui_name=als.ens['button apply'])
        btn_cancel = als.be.button(ui_name=als.ens['button cancel'])
        rcvrs_exist = als.tb.data(columns='', included=False)
        
        self.step.genStep('Add two remote log receivers.')
        self.rcvr_ips = genIpAddr(qty=8)
        min_svrt = self.drive_data['severity']
        svrt = []
        for i in range(8):
            svrt.append(random.choice(min_svrt))
        facility = self.drive_data['facility']
        fac = []
        for i in range(8):
            fac.append(random.choice(facility))
        als.addLogReceiver(self.rcvr_ips[0], svrt[0], fac[0])
        als.addLogReceiver(self.rcvr_ips[1], svrt[1], fac[1])
        
        self.step.genStep('Apply it and verify the configuration is applied successfully through checking rest URL.')
        btn_apply.click(4)
        rcvrs_exist.append([self.rcvr_ips[0], svrt[0], fac[0]])
        rcvrs_exist.append([self.rcvr_ips[1], svrt[1], fac[1]])
        rcvrs_rest = als.getLogReceiverThrURL()
        self.step.genInfo("WebUI: %s. Rest: %s." % (rcvrs_exist, rcvrs_rest))
        assert_true(assertRecordsEqual(rcvrs_exist, rcvrs_rest))
        
        self.step.genStep('Add 5 log receivers randomly and apply.')
        for i in range(3, 8):
            als.addLogReceiver(self.rcvr_ips[i], svrt[i], fac[i])
            rcvrs_exist.append([self.rcvr_ips[i], svrt[i], fac[i]])
        btn_apply.click(6)
        
        self.step.genStep('Verify the 5 receivers are shown in the web page.')
        rcvrs_shown = als.tb.data(columns='', included=False)
        assert_true(assertRecordsEqual(rcvrs_exist, rcvrs_shown))
        
        self.step.genStep('Click icon "X" to delete all the receivers.')
        als.tb.delete()
        btn_apply.click(2)
        
        self.step.genStep('Verify all the receivers disappear from the web page.')
        rcvrs_rest = als.getLogReceiverThrURL()
        rcvrs_shown = als.tb.data(columns='', included=False)
        self.step.genInfo("WebUI: %s. Rest: %s." % (rcvrs_shown, rcvrs_rest))
        assert_true(assertRecordsEqual(rcvrs_shown, rcvrs_rest))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
