import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.pppoetab,
    pytest.mark.test_pppoetab_edit_cancel
]
class TestpppoeTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in PPPoE tab works well.
    author: yizhang
    """
    def init(self):
        self.report = Pppoetab()
        self.report.vel = self.report.be.el['vxoa_conf_pppoe']
        
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'router'))
        spsession.close()
    
    def extra(self):
        self.edit_sec = self.report.be.icon(attr=self.report.vel['icon pppoe_dlg'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()
        button_set = self.report.be.icon(attr=self.common_el['icon btn_set'], section=self.edit_section).xpath
        self.apply_btn = self.report.be.button(ui_name=self.common_el['button apply'], section=button_set)
        self.apply_btn.click()
        self.report.waitWaitingDialogInvisiable()
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add']).click(2)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox a_p_user_name'], section=self.report.be.icon(attr=self.report.vel['icon pppoe_ctn']).xpath, axes='following-sibling').set(genRandomChar('alphabet', 8))
        self.report.be.inputbox(ui_name=self.report.vel['inputbox a_p_password'], section=self.report.be.icon(attr=self.report.vel['icon pppoe_ctn']).xpath, axes='following-sibling').set(genRandomChar('alphabet', 8))
        self.report.be.button(ui_name=self.report.vel['button a_p_add'], section=self.report.be.icon(attr=self.report.vel['icon pppoe_ctn']).loc.find_element_by_xpath("../..")).click(1)
        
    def getSettings(self):
        settings = []
        settings.append(sorted(self.report.vtb.data()))
        return settings
    
    def restore(self):
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'bridge'))
        spsession.close()
    
    def test_pppoeTabEditCancel(self):
        self.gmsEditCancelTemp()
