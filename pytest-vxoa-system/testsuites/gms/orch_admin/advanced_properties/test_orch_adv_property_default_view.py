import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.advanced_properties,
    pytest.mark.test_advPropertiesDefView,
    pytest.mark.sanity_test
]

class TestAdvPropertiesDefView(unittest.TestCase):
    """
    Verify the default view of Advanced Properties.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_advPropertiesDefView(self):
        self.aps = aps = AdvProperties()
        menu = Menu()
        time.sleep(30)
        menu.open(aps.menu_nav[0],aps.menu_nav[1])

        self.step.genStep("Verify the title is '%s'." % aps.el['text title'])
        assert_equal(aps.be.icon(attr=aps.el['icon title'],comment='Title', ignore_hidden=True, attr_partial=False).text,aps.el['text title'])
        
        self.step.genStep('Verify close icon is displayed and enabled.')
        self.xclose = aps.be.button(ui_name=aps.el['button xclose'], section=aps.el['text title'])
        assert_true(self.xclose.is_displayed() and self.xclose.is_enabled())
        
        self.step.genStep('Verify all buttons are displayed and their status are right.')
        btn_apply = aps.be.button(ui_name=aps.el['button apply'], section=aps.el['text title'])
        btn_close = aps.be.button(ui_name=aps.el['button close'], section=aps.el['text title'])
        btn_restore = aps.be.button(ui_name=aps.el['button restore'], section=aps.el['text title'])
        assert_true(btn_restore.is_enabled())
        assert_true(btn_close.is_enabled())
        assert_false(btn_apply.is_enabled())
        
        time.sleep(10)
        self.step.genStep("Verify table header is displayed correctly")
        exp = list(aps.be.dict_filter(aps.el, ['table']).values())
        exp.sort()
        act = aps.tb.header
        act.sort()
        self.step.genInfo('Exp: %s, act: %s' % (exp, act))
        assert_equal(exp, act)
        
        self.step.genStep('Verify every property is displayed in the table.')
        exp_properties = list(aps.be.dict_filter(aps.el, ['text pro_']).values())
        exp_properties.sort()
        real_properties = [x[0] for x in aps.tb.data()]
        real_properties.sort()
        assert_equal(exp_properties, real_properties)
        
    def tearDown(self):
        try:
            self.step.genStep('Close this dialog and logout.')
            self.xclose.click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
