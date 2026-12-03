import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.wccp,
    pytest.mark.TestConfWCCPDefaultViewBridge
]
class TestConfWCCPDefaultViewBridge(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "WCCP" page in bridge mode.
    author: yizhang
    """
    def init(self):
        self.page = WCCP()
        self.exp_btn_status = {self.page.el['button def_add_sg']: True,
                                self.page.el['button def_refresh']: True,
                                self.page.el['button def_apply']: False,
                                self.page.el['button def_cancel']: False}
        self.title_section = self.page.be.icon(attr=self.page.el['icon title_section'])
        self.help_section = self.title_section.xpath
        self.verify_button_link_text_status_needed = False
        
    def el_is_displayed(self):
        self.step.genInfo('Verify text "%s" is displayed.' % self.page.el['text tip'])
        assert_true(self.page.be.text(ui_name=self.page.el['text tip']).is_displayed())
    
    def get_table_header(self):
        self.exp_hdrs = []
    
    def test_ConfWCCPDefaultViewBridge(self):
        self.vxoaDefaultViewTemp()
