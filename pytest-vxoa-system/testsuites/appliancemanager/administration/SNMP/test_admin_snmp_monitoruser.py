import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SNMP,
    pytest.mark.TestMonitorAdminSNMP,
    pytest.mark.monitoruser
]
class TestMonitorAdminSNMP(unittest.TestCase):
    """
    Verify web page 'Administration -  SNMP' works well in monitor mode. 
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitoruser"][0], self.drive_data["monitoruser"][1]))
    
    def test_MonitorAdminSNMP(self):
        snmp = AdminSNMP()
        els = snmp.be.el["vxoa_admin_snmp"]
        set_en_snmp = False
        set_en_snmp_traps = not snmp.be.checkbox(ui_name=els["checkbox enable_snmp_traps"], ignore_hidden=True).value
        set_dt_comm = genRandomChar("alphabet", 8)
        
        test_data = [[snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True), set_en_snmp], 
                        [snmp.be.checkbox(ui_name=els["checkbox enable_snmp_traps"], ignore_hidden=True), set_en_snmp_traps], 
                        [snmp.be.inputbox(ui_name=els["inputbox default_trap_community"], ignore_hidden=True), set_dt_comm]]
        for td in test_data:
            self.step.genStep("Just change one setting about snmp randomly.")
            td[0].set(td[1])
    
            self.step.genStep("Click Apply and verify error message is displayed")
            snmp.be.button(ui_name=els["button apply"]).click(1)
            snmp.waitWaitingDialogInvisiable()
            assert_true(snmp.be.text(ui_name=els["text alert_no_permission"]).is_displayed())
            snmp.be.button(ui_name=els["button cancel"]).click(1)
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
