import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monqos,
    pytest.mark.TestMonQoSDefaultView
]
class TestMonQoSDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    sel-657:Verify the default view of "QoS" page.
    author: yizhang
    """
    def init(self):
        self.page = MonQoS()
        self.exp_btn_status = {self.page.el['button def_1hr']: True,
                                self.page.el['button def_12hr']: True,
                                self.page.el['button def_24hr']: True,
                                self.page.el['button def_7d']: True,
                                self.page.el['button def_30d']: True,
                                self.page.el['button def_download']: True,
                                self.page.el['button def_refresh']: True,
                                self.page.el['button def_dscp']:True,
                                self.page.el['button def_tc']:True}
        self.title_section = self.page.be.icon(attr=self.page.el['icon title_section'])
        self.help_section = self.title_section.xpath
        self.link_section = self.page.be.icon(attr=self.page.el['icon link_section']).xpath
        self.target_url = {self.page.el['link widget_qos']:self.drive_data['urls'][0], self.page.el['link widget_shaper']:self.drive_data['urls'][1]}
        
    def get_table_header(self):
        self.exp_hdrs = [list(self.page.be.dict_filter(self.page.el, ['table dscp']).values())]
        self.act_hdrs = [self.page.tb.header]
        
    def el_is_displayed(self):
        self.step.genInfo("Verify the Inputbox 'Search' is displayed")
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_search']).is_displayed()
        self.step.genInfo("Verify lan wan legend is displayed.")
        assert_true(self.page.be.icon(attr=self.page.el['icon legend']).is_displayed())
        self.step.genInfo("Verify buttons '%s' and '%s' are selected by default." % (self.page.el['button def_1hr'], self.page.el['button def_dscp']))
        assert_true(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_1hr']).attr_class)
        assert_true(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_dscp']).attr_class)
    
    def after(self):
        self.page.be.button(ui_name=self.page.el['button def_tc']).click()
        self.page.waitWaitingDialogInvisiable()
        self.exp_hdrs = list(self.page.be.dict_filter(self.page.el, ['table tc']).values())
        self.act_hdrs = self.page.tb.header
        self.step.genStep("Verify the traffic class table header is correct.")
        self.step.genInfo("Expected: %s, actual: %s" % (self.exp_hdrs, self.act_hdrs))
        assert_equal(sorted(self.exp_hdrs),sorted(self.act_hdrs))
    
    def test_monQoSDefaultView(self):
        self.vxoaDefaultViewTemp()
