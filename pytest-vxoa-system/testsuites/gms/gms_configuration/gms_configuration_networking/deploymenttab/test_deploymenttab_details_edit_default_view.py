import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_details_edit_default_view
]
class TestDeploymentTabDetailsEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Deployment-Details"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = DeploymentTab(False)
        self.report.vel = self.report.be.el['vxoa_conf_deployment']
        self.exp_btn_status = {self.report.vel['button def_router']:True, self.report.vel['button def_bridge']:True, 
                               self.report.vel['button def_server']:True}
    
    def before(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_details'])
        self.report.be.button(ui_name=self.report.el['button def_details']).click(1)
    
    def after(self):
        self.step.genStep("Verify current mode is '%s'" % self.report.vel['button def_bridge'])
        btn_attr = self.report.be.button(ui_name=self.report.vel['button def_bridge'], section=self.edit_section).attr_class
        assert_true(self.report.be.el['common_element']['icon active_status'] in btn_attr)
        self.step.genStep("Verify checkbox '%s' is enabled." % self.report.vel['checkbox def_pg_link_down'])
        assert_true(self.report.be.checkbox(ui_name=self.report.vel['checkbox def_pg_link_down'], section=self.edit_section, axes="preceding-sibling").is_enabled())
        bridge_section = self.report.be.icon(attr=self.report.vel['icon bridge_layout']).xpath
        for key,val in self.report.be.dict_filter(self.report.vel,['text common_','text next_hop','text bandwidth','text kbps','inputbox total_','text +ip_addr','text +bridge_interface','checkbox inbound_shaper']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.report.be.auto_detect(element_type=key, ui_name=val, section=bridge_section)
            assert_true(tgt_el.is_displayed())
        
    def test_DeploymentTabDetailsEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
