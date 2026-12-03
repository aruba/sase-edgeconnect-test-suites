import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.UM,
    pytest.mark.TestMonitorAdminUser,
    pytest.mark.monitoruser
]
class TestMonitorAdminUser(unittest.TestCase):
    """
    Verify web page 'Administration - User' works well in monitor mode. 
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        user_name = self.drive_data['monitor_account'][0]
        passwd = self.drive_data['monitor_account'][1]
        assert_true(Login().login(user_name, passwd))
    
    def test_monitorAdminUser(self):
        self.step.genStep('Verify user account can not be added.')
        admusers = AdminUMUsers()
        admusers.be.button(ui_name=admusers.el['button def_add']).click(1)
        rdm_str = genRandomChar('alphabet', 16) + '1@'
        cap_role = random.choice(['admin', 'monitor'])
        admusers.ua_tb.set(value=[rdm_str, cap_role, rdm_str, rdm_str])
        btn_apply = admusers.be.button(ui_name=admusers.el['button apply'])
        btn_apply.click()
        admusers.waitWaitingDialogInvisiable()
        assert_true(admusers.be.text(ui_name=admusers.be.el['common_element']['text no_permission']).is_displayed())
        admusers.ua_tb.delete()
        
        self.step.genStep('Verify user account can not be disabled or enabled.')
        admusers.ua_tb.set(row='monitor', value={admusers.el['table ua_enabled']:False})
        btn_apply.click(2)
        admusers.waitWaitingDialogInvisiable()
        assert_true(admusers.be.text(ui_name=admusers.be.el['common_element']['text no_permission']).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
