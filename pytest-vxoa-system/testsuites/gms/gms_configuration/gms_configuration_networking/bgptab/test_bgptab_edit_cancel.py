import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.bgptab,
    pytest.mark.test_bgptab_edit_cancel
]
class TestBgpTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in BGP tab works well.
    author: yizhang
    """
    def init(self):
        self.report = BgpTab()
        self.report.vel = self.report.be.el['vxoa_conf_bgp']
    
    def extra(self):
        self.enable = self.report.be.checkbox(ui_name=self.report.vel['checkbox def_enable'], section=self.edit_section, axes='following-sibling', ignore_hidden=True)
        self.autonomous = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_system'], section=self.edit_section, axes='following-sibling', ignore_hidden=True)
        self.router = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_route'], section=self.edit_section, axes='following-sibling', ignore_hidden=True)
        self.bgp_peer = self.report.be.checkbox(ui_name=self.report.vel['checkbox def_bgp_peer'], section=self.edit_section, axes='following-sibling', ignore_hidden=True)
        self.report.vtb = self.report.tb(table=self.edit_section)
    
    def config(self):
        self.enable.set(True)
        self.autonomous.set(random.randint(0,65535))
        self.router.set(genIpAddr()[0])
        self.bgp_peer.set(True)
        self.report.be.button(ui_name=self.report.vel['button def_add']).click()
        self.report.be.inputbox(ui_name=self.report.vel['inputbox p_ip'], section=self.report.vel['section p_add'], axes='following-sibling').set(genIpAddr()[0])
        self.report.be.inputbox(ui_name=self.report.vel['inputbox p_asn'], section=self.report.vel['section p_add'], axes='following-sibling').set(random.randint(0,65535))
        self.report.be.inputbox(ui_name=self.report.vel['inputbox p_metic_delta'], section=self.report.vel['section p_add'], axes='following-sibling').set(random.randint(0,2147482648))
        self.report.be.button(ui_name=self.report.vel['button p_add'], section=self.report.vel['section p_add']).click(1)
        
    def getSettings(self):
        settings = []
        settings.append(self.enable.value)
        settings.append(self.autonomous.value)
        settings.append(self.router.value)
        settings.append(self.bgp_peer.value)
        settings.append(sorted(self.report.vtb.data()))
        return settings
    
    def test_BgpTabEditCancel(self):
        self.gmsEditCancelTemp()
