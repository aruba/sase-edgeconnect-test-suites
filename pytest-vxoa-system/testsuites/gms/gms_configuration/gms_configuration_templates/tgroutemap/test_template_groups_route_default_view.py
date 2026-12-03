import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgroutemap,
    pytest.mark.test_template_groups_route_default_view,
    pytest.mark.sanity_test
]
class TestTemplateGroupsRouteDefaultView(unittest.TestCase):
    """
    Verify status and value of default web elements are right.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_TemplateGroupsRouteDefaultView(self):
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        el = self.tg.be.el['gms_templates_route_policies']
        temp = self.tg.el['link tn_route_policies']
        self.step.genStep("Switch to '%s'." % temp)
        self.tg.switchTemplate(temp)
        tgels = self.tg.be.el['gms_templates']
        qs_sec = self.tg.be.icon(attr=tgels['icon temp_cont']).xpath
        
        self.step.genStep('Verify all default elements are displayed')
        for key,val in list(self.tg.be.dict_filter(el, ['inputbox def_search', 'checkbox def_active','text title','button add_','button rename_']).items()):
            auto_test = self.tg.be.auto_detect(element_type=key, ui_name=val, section=qs_sec)
            self.step.genInfo("'%s' is displayed" % val)
            assert_true(auto_test.is_displayed() and auto_test.is_enabled()) 
        
        self.step.genStep('Verify button delete_map is displayed and not enabled.')
        delete_map = self.tg.be.button(ui_name=el['button delete_map'], section=qs_sec)
        assert_true(delete_map.is_displayed() and (not delete_map.is_enabled()))
        
        self.step.genStep("Verify table header is displayed correctly")
        exp = list(self.tg.be.dict_filter(el, ['table']).values())
        exp.sort()
        act = [x for x in self.tg.tb.header if x]
        act.sort()
        self.step.genInfo('Exp: %s, act: %s' % (exp, act))
        assert_equal(exp, act)
        
        self.step.genStep('Verfy help icon is displayed and enabled.')
        help_link = self.tg.be.icon(attr=el['icon help_link'], ignore_hidden=True,section=qs_sec)
        assert_true(help_link.is_enabled() and help_link.is_displayed())
        
        self.step.genStep('Click help icon, Verify the help content is displayed.')
        help_link.click(1)
        help_cnt = self.tg.be.icon(attr=el['icon help_cnt'], attr_partial=True,section=qs_sec)
        assert_true(help_cnt.is_displayed())
        
        self.step.genStep('Click help icon again, Verify the help content is concealed.')
        help_link.click()
        assert_false(help_cnt.is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
