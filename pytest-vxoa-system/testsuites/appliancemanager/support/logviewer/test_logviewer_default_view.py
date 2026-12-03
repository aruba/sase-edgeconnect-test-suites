import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.logviewer,
    pytest.mark.test_logviewer_default_view
]
class TestLogViewerDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Log Viewer page
    author: rwei
    """
    def init(self):
        self.page = SupportLogViewer()
        self.exp_btn_status = {self.page.el['button def_retrieve_logs']:False}
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.title_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        
    def el_is_displayed(self):
        for key,val in list(self.page.be.dict_filter(self.page.el,['inputbox def_', 'select def_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val,ignore_hidden=True).is_displayed())
        
    def get_table_header(self):
        self.exp_hdrs = [list(self.page.be.dict_filter(self.page.el, ['table event_']).values()),
                         list(self.page.be.dict_filter(self.page.el, ['table audit_']).values()),
                         list(self.page.be.dict_filter(self.page.el, ['table alarm_']).values())]
        self.act_hdrs = [self.page.tb.header]
        for opt in [self.page.el['text option_audit'], self.page.el['text option_alarm']]:
            self.page.be.select(ui_name=self.page.el['select def_type']).set(opt)
            self.page.be.button(ui_name=self.page.el['button def_retrieve_logs']).click(1)
            self.page.waitWaitingDialogInvisiable(timeout=60)
            self.act_hdrs.append(self.page.tb.header)
        
    def before(self):
        self.step.genStep("Verify the select options.")
        exp_opts = list(self.page.be.dict_filter(self.page.el, ['text option_']).values())
        act_opts = self.page.be.select(ui_name=self.page.el['select def_type']).options
        self.step.genInfo("Expected: %s, actual: %s" % (exp_opts,act_opts))
        assert_equal(sorted(exp_opts),sorted(act_opts))
        def_opts = self.page.be.select(ui_name=self.page.el['select def_type']).value
        self.step.genInfo("Defaut option: %s" % (def_opts))
        assert_equal(def_opts, self.page.el['text option_event'])
        
    def test_LogViewerDefaultView(self):
        self.vxoaDefaultViewTemp()
