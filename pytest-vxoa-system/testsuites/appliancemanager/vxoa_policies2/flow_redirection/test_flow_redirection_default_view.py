import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.flowredirection,
    pytest.mark.test_flow_redirection_default_view
]
class TestFlowRedirectionDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Flow Redirection - Configuration page
    author: rwei
    """
    def init(self):
        self.page = FlowRedirection()
        self.exp_btn_status = {self.page.el['button def_add_entry']:True,self.page.el['button def_apply']:False,self.page.el['button def_cancel']:False}
        self.target_url = {self.page.el['link def_widget_monitor']:self.drive_data['monitor_statistics_title'][0]}
        
    def el_is_displayed(self):
        for key,val in list(self.page.be.dict_filter(self.page.el,['checkbox def_enable','checkbox def_wait_time','checkbox def_interface']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val,axes='following-sibling',ignore_hidden=True).is_displayed())
    
    def test_flow_redirection_default_view(self):
        self.vxoaDefaultViewTemp()
