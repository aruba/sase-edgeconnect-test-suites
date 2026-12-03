import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.proxy_config,
    pytest.mark.test_proxy_config_invalidation
]
class TestProxyConfigInvalidation(unittest.TestCase):
    """
    GMS-10646:Verify error message can be given for input of invalid value.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())

    def test_ProxyConfigInvalidation(self):
        pc = ProxyConfiguration()
        self.step.genStep('Open dialog of "{}".'.format(pc.el['text def_dialog_title']))
        gms_menu = Menu()
        gms_menu.open(pc.menu_nav[0], pc.menu_nav[1])
        pc.be.checkbox(ui_name=pc.el['checkbox def_proxy']).set(True)
        hn = pc.be.inputbox(ui_name=pc.el['inputbox def_host'])
        hp = pc.be.inputbox(ui_name=pc.el['inputbox def_port'])
        un = pc.be.inputbox(ui_name=pc.el['inputbox def_username'])
        pd = pc.be.inputbox(ui_name=pc.el['inputbox def_password'])
        
        self.step.genStep('Input more than 65 charactors for proxy host and verify error message "{}" is given.'.format(pc.el['text err_msg1']))
        hn.set(genRandomChar(length=65))
        assert_true(pc.be.text(ui_name=pc.el['text err_msg1'], section=pc.el['inputbox def_host']).is_displayed())
        
        self.step.genStep('Input more any charactors for host port and verify error message "{}" is given.'.format(pc.el['text err_msg2']))
        hp.set(genRandomChar(length=2))
        assert_true(pc.be.text(ui_name=pc.el['text err_msg2'], section=pc.el['inputbox def_port']).is_displayed())
        
        self.step.genStep('Input more than 32 charactors for user name and verify error message "{}" is given.'.format(pc.el['text err_msg3']))
        un.set(genRandomChar(length=33))
        assert_true(pc.be.text(ui_name=pc.el['text err_msg3'], section=pc.el['inputbox def_username']).is_displayed())
        
        self.step.genStep('Input more than 65 charactors for password and verify error message "{}" is given.'.format(pc.el['text err_msg1']))
        pd.set(genRandomChar(length=65))
        assert_true(pc.be.text(ui_name=pc.el['text err_msg1'], section=pc.el['inputbox def_password']).is_displayed())
        
        self.step.genStep('Verify button apply is disabled.')
        btn_apply = pc.be.button(ui_name=pc.el['button def_apply'])
        assert_false(btn_apply.is_enabled())
        
        self.step.genStep('Set every thing to normal and verify all error message is concealed and apply button is enabled.')
        hn.set(genRandomChar(length=64))
        hp.set(random.randrange(1024, 65534))
        un.set(genRandomChar(length=32))
        pd.set(genRandomChar(length=64))
        assert_false(pc.be.icon(attr=pc.el['icon err_msg'], section=pc.el['inputbox def_host']).is_displayed())
        assert_false(pc.be.icon(attr=pc.el['icon err_msg'], section=pc.el['inputbox def_port']).is_displayed())
        assert_false(pc.be.icon(attr=pc.el['icon err_msg'], section=pc.el['inputbox def_username']).is_displayed())
        assert_false(pc.be.icon(attr=pc.el['icon err_msg'], section=pc.el['inputbox def_password']).is_displayed())
        assert_true(btn_apply.is_enabled())
        
        self.step.genStep('Only clear host name and verify button apply is disabled.')
        hn.set('')
        assert_false(btn_apply.is_enabled())
        hn.set(genRandomChar(length=64))
        
        self.step.genStep('Only clear host port and verify button apply is disabled.')
        hp.set('')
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
