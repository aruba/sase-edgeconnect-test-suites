import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.system,
    pytest.mark.test_system_default_view
]
class TestSystemDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view in System page
    author: rwei
    """
    def init(self):
        self.page = System()
        self.exp_btn_status = {self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False}
        self.el_section = self.page.be.icon(attr=self.page.el['icon settings_area']).xpath
        
    def el_is_displayed(self):
        for key,val in self.page.be.dict_filter(self.page.el,['checkbox def_','select def_','inputbox def_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val, axes='following-sibling', section=self.el_section).is_displayed())
        
    def after(self):
        self.step.genStep("Verify the select options are correct.")
        exp_nm = list(self.page.be.dict_filter(self.page.el,['text media_type_']).values())
        act_nm = self.page.be.select(ui_name=self.page.el['select def_nm_mode'], section=self.el_section).options
        self.step.genInfo("Expected options: %s. Actual options: %s" % (exp_nm, act_nm))
        assert_equal(sorted(exp_nm),sorted(act_nm))
        exp_ef = list(self.page.be.dict_filter(self.page.el,['text excess_flow_']).values())
        act_ef = self.page.be.select(ui_name=self.page.el['select def_excess_flow'], section=self.el_section).options
        self.step.genInfo("Expected options: %s. Actual options: %s" % (exp_ef, act_ef))
        assert_equal(sorted(exp_ef),sorted(act_ef))
        
    def test_SystemDefaultView(self):
        self.vxoaDefaultViewTemp()
