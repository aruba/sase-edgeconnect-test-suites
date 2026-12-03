import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgdatetime,
    pytest.mark.test_tgdatetime_default_view,
    pytest.mark.sanity_test
]
class TestTGDateTimeDefaultView(unittest.TestCase):
    """
    Verify the default view of Date/Time Template
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_TGDateTimeDefaultView(self):
        tg = TemplateGroups()
        menu = Menu()
        menu.open(tg.menu_nav[0],tg.menu_nav[1])
        el = tg.be.el['gms_templates_datetime']
        self.step.genStep("Switch to '%s' template" % tg.be.el['gms_templates']['link tn_datetime'])
        tg.switchTemplate(tg.be.el['gms_templates']['link tn_datetime'])
        
        self.step.genStep("Verify web elements are displayed.")
        for key,val in list(tg.be.dict_filter(el,['text ui_', 'button', 'radiobutton', 'select']).items()):
            self.step.genInfo("Verify '%s' element is displayed." % val)
            assert_true(tg.be.auto_detect(element_type=key,ui_name=val).is_displayed())
        
        self.step.genStep("Verify the default option of time zone")
        assert_equal(tg.be.select(ui_name=el['select timezone']).value, el['text default_timezone'])
        
        self.step.genStep("Verify button 'Add' is disabled")
        assert_false(tg.be.button(ui_name=el['button add']).is_enabled())
        
        self.step.genStep("Verify the default selection")
        assert_true(tg.be.radiobutton(ui_name=el['radiobutton manual']).value)
        
        self.step.genStep("Verify the table")
        assert_equal(tg.tb.header, [el['table hdr_server'],el['table hdr_version'],''])
        assert_false(tg.tb.data())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
