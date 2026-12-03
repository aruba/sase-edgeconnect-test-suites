import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_outbound_edit_cancel
]
class TestShaperTabOutboundEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in Shaper - Outbound Tab works well.
    author: yizhang
    """
    def init(self):
        self.report = ShaperTab()
        self.report.vel = self.report.be.el['vxoa_conf_shaper']
        
    def extra(self):
        self.ob_sec1 = self.report.be.icon(attr=self.report.vel['icon ob_btns'], attr_partial=False).loc
        self.ob_sec3 = self.report.be.icon(attr=self.report.vel['icon margin_ctn'], attr_partial=False, ignore_hidden=True).loc.find_element_by_xpath("..")
        self.ob_sec4 = self.report.be.icon(attr=self.report.vel['icon pt_max']).loc.find_element_by_xpath("..")
        self.add_shaper = self.report.be.button(ui_name=self.report.vel['button def_add_shaper'], section=self.ob_sec1)
        self.del_shaper = self.report.be.button(ui_name=self.report.vel['button def_del_shaper'], section=self.ob_sec1)
        self.shaper_name = self.report.be.select(ui_name=self.report.vel['select shaper_name'], section=self.ob_sec1)
        self.max_bw = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_wan_max_bw'], section=self.ob_sec3)
        self.pt_bw = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_max_bw'], section=self.ob_sec4)
        self.report.vtb = self.report.tb(table=self.ob_sec3)
    
    def config(self):
        self.add_shaper.click()
        create_sec = self.report.be.icon(attr=self.report.vel['icon dialog_crt_shp_out']).xpath
        selector = self.report.be.select(section=create_sec)
        selector.set(random.choice(selector.options))
        self.report.be.button(ui_name=self.report.vel['button add'], section=create_sec).click()
        self.report.vtb.set(row=1, value=[None, genRandomChar('alphabet', 8), random.randint(1,10), random.randint(1,100), None, random.randint(1, 100), random.randint(1, 100), None, random.randint(1, 100), random.randint(1, 100)])
        self.max_bw.set(random.randint(1, 4000))
        self.pt_bw.set(random.randint(1, 4000))
    
    def getSettings(self):
        settings = []
        settings.append(self.shaper_name.value)
        settings.append(self.max_bw.value)
        settings.append(self.report.vtb.data())
        settings.append(self.pt_bw.value)
        return settings
    
    def test_ShaperTabOutboundEditCancel(self):
        self.gmsEditCancelTemp()
