import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_outbound_edit_default_view
]
class TestShaperTabOutboundEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Edit dialog in Shaper - Outbound Tab.
    author: yizhang
    """
    def init(self):
        self.report = ShaperTab()
        self.report.vel = self.report.be.el['vxoa_conf_shaper']
        self.exp_btn_status = {self.report.vel['button def_add_shaper']:True, self.report.vel['button def_del_shaper']:False, self.report.vel['button def_inbound']:True, self.report.vel['button def_outbound']:True}
    
    def __verifyElements(self, def_keys, sec, ui_partial=False):
        for key,val in list(self.report.be.dict_filter(self.report.vel,def_keys).items()):
            if val in [self.common_el['button apply'],self.common_el['button cancel']]: continue
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=sec, ui_name_partial=ui_partial).is_displayed())
            if val in self.exp_btn_status:
                self.step.genInfo("Verify '{0}' is {1}.".format(val,"enabled" if self.exp_btn_status[val] else "disabled"))
                assert_true(self.report.be.button(ui_name=val, section=self.edit_section).is_enabled() == self.exp_btn_status[val])
        
    def verifyDefaultElements(self):
        self.ob_sec1 = self.report.be.icon(attr=self.report.vel['icon ob_btns'], attr_partial=False).loc
        self.__verifyElements(['button def_add_shaper', 'button def_del_shaper', 'checkbox enable_shaper', 'select shaper_name'], self.ob_sec1)
        self.ob_sec2 = self.ob_sec1.find_element_by_xpath("..")
        self.__verifyElements(['button def_inbound', 'button def_outbound'], self.ob_sec2)
        self.ob_sec3 = self.report.be.icon(attr=self.report.vel['icon pt_max']).loc.find_element_by_xpath("..")
        self.__verifyElements(['inputbox def_max_bw'], self.ob_sec3)
        self.ob_sec4 = self.report.be.icon(attr=self.report.vel['icon margin_ctn'], attr_partial=False, ignore_hidden=True).loc.find_element_by_xpath("..")
        self.__verifyElements(['inputbox def_wan_max_bw', 'link def_', 'inputbox def_search'], self.ob_sec4, True)
        
        self.step.genStep("Verify Outbound tab is selected.")
        assert_true(self.common_el['icon active_status'] in self.report.be.button(ui_name=self.report.vel['button def_outbound'], section=self.ob_sec2).attr_class)
        
    def test_ShaperTabOutboundEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
