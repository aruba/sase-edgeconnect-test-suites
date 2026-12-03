import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.deployment,
    pytest.mark.test_deployment_bridge_default_view
]
class TestDeploymentBridgeDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of bridge mode
    author: rwei
    """
    def init(self):
        self.page = ConfDeployment()
        self.title_section = self.help_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.exp_btn_status = {self.page.el['button def_router']:True,
                               self.page.el['button def_bridge']:True,
                               self.page.el['button def_server']:True,
                               self.page.el['button def_apply'] :False,
                               self.page.el['button def_cancel']:False}
        self.exp_checkbox_status = {self.page.el['checkbox def_pg_link_down']:True}
        self.target_url = {self.page.el['link widget_config_interfaces']:self.drive_data['conf_ints_url'][0],
                           self.page.el['link widget_config_routes']:self.drive_data['conf_routes_url'][0]}
        
    def el_is_displayed(self):
        for key,val in self.page.be.dict_filter(self.page.el,['checkbox def_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section, axes="preceding-sibling")
            assert_true(tgt_el.is_displayed())
            self.step.genInfo("Verify '{0}' is {1}.".format(val,"enabled" if self.exp_checkbox_status[val] else "disabled"))
            assert_true(tgt_el.is_enabled() == self.exp_checkbox_status[val])
        bridge_section = self.page.be.icon(attr=self.page.el['icon bridge_layout']).xpath
        for key,val in self.page.be.dict_filter(self.page.el,['text common_','text next_hop','text bandwidth','text kbps','inputbox total_','text +ip_addr','text +bridge_interface','checkbox inbound_shaper']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=bridge_section)
            assert_true(tgt_el.is_displayed())
        
    def before(self):
        self.step.genStep("Verify current mode is '%s'" % self.page.el['button def_bridge'])
        btn_attr = self.page.be.button(ui_name=self.page.el['button def_bridge'], section=self.el_section).attr_class
        assert_true(self.page.be.el['common_element']['icon active_status'] in btn_attr)
        
    def test_deploymentBridgeDefaultView(self):
        self.vxoaDefaultViewTemp()
