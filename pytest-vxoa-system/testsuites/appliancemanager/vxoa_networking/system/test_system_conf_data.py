import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.system,
    pytest.mark.test_system_conf_data
]
class TestSystemConfData(unittest.TestCase):
    """
    Verify system configuration is correct
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SystemConfData(self):
        self.page = System()
        self.step.genStep("Get configuation from Rest")
        rest_data = self.page.parseSystemRest()
        el_section = self.page.be.icon(attr=self.page.el['icon settings_area']).xpath
        for key,val in self.page.be.dict_filter(self.page.el,['checkbox def_','select def_','inputbox def_']).items():
            webui_val = self.page.be.auto_detect(element_type=key, ui_name=val, axes='following-sibling', section=el_section).value
            rest_val = rest_data[val]
            self.step.genInfo("%s WebUI: %s. Rest: %s." % (val, webui_val, rest_val))
            assert_equal(webui_val, rest_val)
        for key,val in self.page.be.dict_filter(self.page.el,['text def_info']).items():
            rest_val = rest_data[val]
            self.step.genInfo("Verify text %s for %s is displayed." % (rest_val, val))
            assert_true(self.page.be.text(ui_name=rest_val, section=el_section).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
