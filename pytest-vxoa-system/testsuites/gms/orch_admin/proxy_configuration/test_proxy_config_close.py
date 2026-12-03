import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.proxy_config,
    pytest.mark.test_proxy_config_close
]
class TestProxyConfigClose(unittest.TestCase):
    """
    GMS-10641:Verify close button and icon "X" work well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())

    def test_ProxyConfigClose(self):
        pc = ProxyConfiguration()
        self.step.genStep('Open dialog of "{}".'.format(pc.el['text def_dialog_title']))
        gms_menu = Menu()
        gms_menu.open(pc.menu_nav[0], pc.menu_nav[1])
        
        self.step.genStep('Verify the dialog is dispalyed.')
        whole_icon = pc.be.icon(attr=pc.be.el['common_element']['icon whole_dlg'])
        assert_true(whole_icon.is_existed())
        
        self.step.genStep('Click button close and verify this dialog is closed.')
        pc.be.button(ui_name=pc.el['button def_close']).click(0.5)
        assert_false(whole_icon.is_existed())
        
        self.step.genStep('Open dialog of "{}".'.format(pc.el['text def_dialog_title']))
        gms_menu.open(pc.menu_nav[0], pc.menu_nav[1])
        
        self.step.genStep('Verify the dialog is dispalyed.')
        whole_icon = pc.be.icon(attr=pc.be.el['common_element']['icon whole_dlg'])
        assert_true(whole_icon.is_existed())
        
        self.step.genStep('Click close icon "X" and verify this dialog is closed.' )
        pc.be.button(ui_name=pc.el['button def_close_x'], section=pc.el['text def_dialog_title']).click(0.5)
        assert_false(whole_icon.is_existed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning('Exception: %s' % e)
        finally:
            Sel().quit()
