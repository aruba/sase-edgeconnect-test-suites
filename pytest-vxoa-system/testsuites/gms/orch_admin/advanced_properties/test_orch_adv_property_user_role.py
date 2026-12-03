import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.advanced_properties,
    pytest.mark.test_advPropertiesUserRole,
    pytest.mark.userrole
]
class TestAdvPropertiesUserRole(unittest.TestCase):
    '''
    Sel-1353:Verify monitor user and mgmt user works well.
    author: bdong
    '''
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.aps = AdvProperties()
        self.init_el = self.aps.be.el['initialization']
        self.common_el = self.aps.be.el['common_element']
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.menu.open(self.aps.menu_nav[0], self.aps.menu_nav[1])
        if user == self.init_el['text mgmt_user']:
            self.step.genStep('Click restore button.')
            self.aps.be.button(ui_name=self.aps.el['button restore']).click()
            
            self.step.genStep('Verify button "{}" is enabled.'.format(self.aps.el['button apply']))
            btn_apply = self.aps.be.button(ui_name=self.aps.el['button apply'], section=self.aps.el['text title'])
            assert_true(btn_apply.is_enabled())
            
            self.step.genStep('Click apply and confirm it to reboot gms.')
            btn_apply.click(3)
            self.aps.be.button(ui_name=self.aps.el['button ok']).click(1)
            assert_true(self.aps.be.text(ui_name=self.aps.el['text rebooting']).is_displayed())
            self.aps.waitWaitingDialogInvisiable(120)
            
            self.step.genStep('Verify all properties are changed through checking rest url.')
            rt_dt = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
            def_vals = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES_DEFAULT_VALUE)
            assert_equal(rt_dt,def_vals)
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.aps.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.aps.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.aps.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
        
    def test_advPropertiesUserRole(self):
        self.step.genStep("Login GMS via monitor user.")
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via management user.")
        self.__verify(self.init_el['text mgmt_user'])
            
    def tearDown(self):
        try:
            self.aps.be.button(ui_name=self.aps.el['button xclose'], section=self.aps.el['text title']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
