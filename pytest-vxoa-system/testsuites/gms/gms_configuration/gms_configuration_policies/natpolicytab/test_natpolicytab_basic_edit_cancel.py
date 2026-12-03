import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_basic_edit_cancel
]
class TestNatpolicyTabBasicEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in NAT Policy tab on Basic page works well.
    author: yizhang
    """
    def init(self):
        self.report = NatpolicyTab(True)
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_nat_policy'].items()) + list(self.report.be.el['vxoa_conf_policy'].items()))
    
    def extra(self):
        self.report.be.icon(attr=self.report.vel['icon adv_btn'], section=self.edit_section).click()
        self.nat_ib = self.report.be.checkbox(ui_name=self.report.vel['checkbox nat_inbound'], axes='following-sibling', section=self.edit_section)
        self.nat_ob = self.report.be.checkbox(ui_name=self.report.vel['checkbox nat_outbound'], axes='following-sibling', section=self.edit_section)
        self.fb_ib = self.report.be.checkbox(ui_name=self.report.vel['checkbox nat_inbound'], axes='following-sibling', section=self.edit_section, num=2)
        self.fb_ob = self.report.be.checkbox(ui_name=self.report.vel['checkbox nat_outbound'], axes='following-sibling', section=self.edit_section, num=2)
        self.ip_ib = self.report.be.select(ui_name=self.report.vel['checkbox nat_inbound'], axes='following-sibling', section=self.edit_section)
        self.ip_ob = self.report.be.select(ui_name=self.report.vel['checkbox nat_outbound'], axes='following-sibling', section=self.edit_section)
    
    def config(self):
        self.nat_ib.set(random.choice([True, False]))
        self.nat_ob.set(random.choice([True, False]))
        self.fb_ib.set(random.choice([True, False]))
        self.fb_ob.set(random.choice([True, False]))
        self.ip_ib.set(random.choice(self.ip_ib.options))
        self.ip_ob.set(random.choice(self.ip_ob.options))
        self.report.be.button(ui_name=self.report.vel['button def_add_map'], section=self.edit_section).click(1)
        self.report.be.inputbox(section=self.report.vel['text create_nat_map']).set(genRandomChar('alphabet', 8))
        self.report.be.button(ui_name=self.report.vel['button add']).click(1)
        self.report.be.button(ui_name=self.report.vel['button add_rule']).click()
    
    def getSettings(self):
        settings = [self.nat_ib.value, self.nat_ob.value, self.fb_ib.value, self.fb_ob.value, self.ip_ib.value, self.ip_ob.value]
        self.report.vtb = self.report.tb(table=self.edit_section)
        settings.append(self.report.be.select(section=self.report.be.icon(attr=self.report.vel['icon ad_content']).xpath).value)
        settings.append(self.report.be.checkbox(ui_name=self.report.vel['checkbox active'], axes='preceding-sibling', section=self.edit_section).value)
        settings.append(self.report.vtb.data())
        return settings
        
    def test_NatpolicyTabBasicEditCancel(self):
        self.gmsEditCancelTemp()
