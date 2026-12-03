import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.bgp,
    pytest.mark.test_bgp_default_view
]
class TestBgpDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of 'Configuration - bgp' page.
    author: bdong
    """
    def init(self):
        self.page = ConfBgp()
        self.exp_btn_status = {self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False}
        self.title_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.target_url = {self.page.el['link widget_config_subnet']: self.drive_data['urls'][0],
                           self.page.el['link widget_config_peer']: self.drive_data['urls'][1],
                           self.page.el['link widget_config_ospf']: self.drive_data['urls'][2],
                           self.page.el['link widget_config_ad']: self.drive_data['urls'][3]}
    
    def el_is_displayed(self):
        for key,val in self.page.be.dict_filter(self.page.el,['inputbox def_','checkbox def_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section)
            assert_true(tgt_el.is_displayed())

    def after(self):
        assert_true(self.page.be.button(ui_name=self.page.el['button refresh'],section=self.title_section).is_displayed())
        self.step.genStep("enable the bgp and set the data")
        self.page.be.switch(ui_name=self.page.el['switch def_enable'],section=self.el_section).set(True)
        self.page.be.button(ui_name=self.page.el['button def_add'],section=self.el_section).click(1)
        for key,val in self.page.be.dict_filter(self.page.el,['button p_','link p_','text p_','checkbox p_','inputbox p_','select p_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=self.page.el['section p_add'])
            assert_true(tgt_el.is_displayed())
        
        self.page.be.button(ui_name=self.page.el['button p_close'],section=self.page.el['section p_add']).click(1)

    def test_BgpDefaultView(self):
        self.vxoaDefaultViewTemp()
