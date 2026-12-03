import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.test_currentflows_default_view
]
class TestCurrentFlowsDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of 'Monitoring-Current Flows' page
    author: yizhang
    """
    def init(self):
        self.page = CurrentFlows()
        self.title_section = self.help_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.el_section = self.page.be.icon(attr=self.page.el['icon el_section']).xpath
        self.exp_btn_status = {self.page.el['button def_refresh']: True, self.page.el['button def_customize']: True,
                               self.page.el['button def_export']: True, self.page.el['button def_clear']: True}
        
    def el_is_displayed(self):
        for key,val in self.page.be.dict_filter(self.page.el,['inputbox def_','select def_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())
            
    def get_table_header(self):
        """
        By default, this method is suitable for the page which has no table or only one table.
        If the table has more than one table, please overload this method.
        e.g.:
        self.exp_hdrs=[[tb1_exp_hdr1,tb1_exp_hdr2],[tb2_exp_hdr1,tb2_exp_hdr2]]
        self.act_hdrs = [[tb1_act_hdr1,tb1_act_hdr2],[tb2_act_hdr1,tb2_act_hdr2]]
        """
        self.exp_hdrs = [list(self.page.be.dict_filter(self.page.el, ['table def_']).values())]
        if [x for x in self.exp_hdrs if x]:
            self.act_hdrs = [[x for x in self.page.tb.header if x]]
    
    def after(self):
        self.step.genStep("Verify active buttons")
        for key,val in self.page.be.dict_filter(self.page.el,['button def_all','button def_total','button def_active']).items():
            self.step.genInfo("Verify '%s' is active." % val)
            btn_class = self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).attr_class
            assert_true(self.page.be.el['common_element']['icon active_status'] in btn_class)
        self.step.genStep("Verify default options")
        for key,val in self.page.be.dict_filter(self.page.el,['select def_']).items():
            self.step.genInfo("Verify default option for '%s' is 'All'." % val)
            assert_equal('All', self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).value)
        self.step.genStep("Verify 'Reset' Links")
        self.page.be.link(ui_name=self.page.el['link def_reset_flows'], section=self.el_section).click(1)
        for key,val in self.page.be.dict_filter(self.page.el,['link reset_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())
        self.page.be.link(ui_name=self.page.el['link def_reset_flows'], section=self.el_section).click(1)
        for key,val in self.page.be.dict_filter(self.page.el,['link reset_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_false(self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())
        self.step.genStep("Verify 'Reclassify' Links")
        self.page.be.link(ui_name=self.page.el['link def_reclassify_flows'], section=self.el_section).click(1)
        for key,val in self.page.be.dict_filter(self.page.el,['link reclassify_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())
        self.page.be.link(ui_name=self.page.el['link def_reclassify_flows'], section=self.el_section).click(1)
        for key,val in self.page.be.dict_filter(self.page.el,['link reclassify_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_false(self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())
        self.step.genStep("Verify options in 'Customize' buttons")
        self.page.be.button(ui_name=self.page.el['button def_customize'], section=self.el_section).click(1)
        for key,val in self.page.be.dict_filter(self.page.el,['checkbox customize_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val).is_displayed())
        self.page.be.button(ui_name=self.page.el['button cancel'], ignore_hidden=True).click(1)
        
    def test_CurrentFlowsDefaultView(self):
        time.sleep(3)
        self.vxoaDefaultViewTemp()
