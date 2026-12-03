import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.system,
    pytest.mark.test_system_conf_update
]
class TestSystemConfUpdate(unittest.TestCase):
    """
    Verify system configuration is updated when Contact and Location are changed.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def __verifyConf(self, contact, location):
        self.step.genStep("Set Contact and Location")
        self.contact_loc.set(contact)
        self.location_loc.set(location)
        self.step.genStep("Click Apply button")
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
        self.step.genStep("Verify Contact and Location from WebUI")
        web_contact = self.contact_loc.value
        web_location = self.location_loc.value
        self.step.genInfo("WebUI Contact %s . Location %s" % (web_contact, web_location))
        assert_equal(contact, web_contact)
        assert_equal(location, web_location)
        self.step.genStep("Get configuation from Rest")
        rest_data = self.page.parseSystemRest()
        for key,val in self.page.be.dict_filter(self.page.el,['checkbox def_','select def_','inputbox def_']).items():
            webui_val = self.page.be.auto_detect(element_type=key, ui_name=val, axes='following-sibling', section=self.el_section).value
            rest_val = rest_data[val]
            self.step.genInfo("%s WebUI: %s. Rest: %s." % (val, webui_val, rest_val))
            assert_equal(webui_val, rest_val)
        for key,val in self.page.be.dict_filter(self.page.el,['text def_info']).items():
            rest_val = rest_data[val]
            self.step.genInfo("Verify text %s for %s is displayed." % (rest_val, val))
            assert_true(self.page.be.text(ui_name=rest_val, section=self.el_section).is_displayed())
        
    def test_SystemConfUpdate(self):
        self.page = System()
        self.el_section = self.page.be.icon(attr=self.page.el['icon settings_area']).xpath
        self.contact_loc = self.page.be.inputbox(ui_name=self.page.el['inputbox def_contact'], axes='following-sibling', section=self.el_section)
        self.location_loc = self.page.be.inputbox(ui_name=self.page.el['inputbox def_location'], axes='following-sibling', section=self.el_section)
        contact_org = self.contact_loc.value
        location_org = self.location_loc.value
        contact = genRandomChar("alphabet", 8)
        location = genRandomChar("alphabet", 8)
        self.__verifyConf(contact, location)
        self.__verifyConf(contact_org, location_org)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
