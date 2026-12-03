import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.UM,
    pytest.mark.TestMonitorAdminBanner,
    pytest.mark.monitoruser
]
class TestMonitorAdminBanner(unittest.TestCase):
    """
    Verify web page 'Administration -  Banners' works well in monitor mode. 
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        user_name = self.drive_data['monitor_account'][0]
        passwd = self.drive_data['monitor_account'][1]
        assert_true(Login().login(user_name, passwd))
        self.btn_apply = self.drive_data['buttons'][2]
    
    def test_monitorAdminBanner(self):
        self.step.genStep('Input some characters in text area of login message.')
        new_chars = self.drive_data['message1'][0]
        admban = AdminUMBanners()
        ipb_login = admban.be.textarea(ui_name=admban.ens["text banner_login_msg"], num=1)
        ipb_login.set(new_chars)
        
        
        self.step.genStep('Apply the setting and verify the failure message is right.')
        btn_apply = admban.be.button(ui_name=admban.ens['button apply'])
        btn_apply.click(interval=2)
        assert_true(admban.be.text(ui_name=admban.ens['text forbidden_apply']).is_displayed())
        admban.be.icon(attr=admban.ens['icon msg_close_id']).click()
        
        self.step.genStep('Clear characters of login message.')
        ipb_login.set('')
        
        self.step.genStep('Input some characters in text area of day message.')
        day_msg = admban.be.textarea(ui_name=admban.ens['text banner_day_msg'], num=1)
        day_msg.set(new_chars)
        
        self.step.genStep('Apply the setting and verify the failure message is right.')
        btn_apply.click(interval=2)
        assert_true(admban.be.text(ui_name=admban.ens['text forbidden_apply']).is_displayed())
        admban.be.icon(attr=admban.ens['icon msg_close_id']).click()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
