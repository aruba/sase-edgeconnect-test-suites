import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.proxy_config,
    pytest.mark.test_proxy_config_set_proxy
]
class TestProxyConfigSet(unittest.TestCase):
    """
    GMS-10642:Verify proxy configuration can be enabled or disabled and set correctly.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())

    def test_ProxyConfigSet(self):
        pc = ProxyConfiguration()
        self.step.genStep('Open dialog of "{}".'.format(pc.el['text def_dialog_title']))
        gms_menu = Menu()
        gms_menu.open(pc.menu_nav[0], pc.menu_nav[1])
        
        self.step.genStep('Set check box "{}" to True and do a random setting for proxy.'.format(pc.el['checkbox def_proxy']))
        pc.be.checkbox(ui_name=pc.el['checkbox def_proxy']).set(True)
        hn = genIpAddr()[0]
        hp = random.randrange(1024, 65535)
        un = genRandomChar('alphabet',32)
        pd = genRandomChar(length=64)
        pc.be.inputbox(ui_name=pc.el['inputbox def_host']).set(hn)
        pc.be.inputbox(ui_name=pc.el['inputbox def_port']).set(hp)
        pc.be.inputbox(ui_name=pc.el['inputbox def_username']).set(un)
        pc.be.inputbox(ui_name=pc.el['inputbox def_password']).set(pd)
        
        self.step.genStep('Verify button apply is enabled.')
        btn_apply = pc.be.button(ui_name=pc.el['button def_apply'])
        assert_true(btn_apply.is_enabled())
        
        self.step.genStep('Click button apply and verify success-message is given.')
        btn_apply.click(0.5)
        assert_true(pc.be.text(ui_name=pc.el['text apply_success']).is_displayed())
        
        self.step.genStep('Verify button apply is disabled.')
        assert_false(btn_apply.is_enabled())
        
        self.step.genStep('Close this dialog and verify these setting is applied successfully through checking rest URL.')
        pc.be.button(ui_name=pc.el['button def_close']).click(0.5)
        assert_equal({'useProxy':True, 'proxyHost':hn, 'proxyPort':hp, 'proxyUser':un, 'proxyPassword':pd}, getGmsRestSession(GmsRestURL.PROXY_CONFIG))
        
        self.step.genStep('Reopen this dialog and disable proxy.')
        gms_menu.open(pc.menu_nav[0], pc.menu_nav[1])
        pc.be.checkbox(ui_name=pc.el['checkbox def_proxy']).set(False)
        
        self.step.genStep('Verify every fields are uneditable.')
        assert_false(pc.be.inputbox(ui_name=pc.el['inputbox def_host']).is_enabled())
        assert_false(pc.be.inputbox(ui_name=pc.el['inputbox def_port']).is_enabled())
        assert_false(pc.be.inputbox(ui_name=pc.el['inputbox def_username']).is_enabled())
        assert_false(pc.be.inputbox(ui_name=pc.el['inputbox def_password']).is_enabled())
        
        self.step.genStep('Click button apply and verify success-message is given.')
        btn_apply = pc.be.button(ui_name=pc.el['button def_apply'])
        btn_apply.click(1)
        assert_true(pc.be.text(ui_name=pc.el['text apply_success']).is_displayed())
        
        self.step.genStep('Verify proxy is disabled through checking rest URL')
        assert_equal(False, getGmsRestSession(GmsRestURL.PROXY_CONFIG)['useProxy'])
        
        self.step.genStep('Verify button apply is disabled.')
        assert_false(btn_apply.is_enabled())
        
        self.step.genStep('Close this dialog.')
        pc.be.button(ui_name=pc.el['button def_close']).click(0.5)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning('Exception: %s' % e)
        finally:
            Sel().quit()
