import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_inbound_edit_cancel
]
class TestShaperTabInboundEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in Shaper - Inbound Tab works well.
    author: yizhang
    """
    def init(self):
        self.report = ShaperTab()
        self.report.vel = self.report.be.el['vxoa_conf_shaper']
        
    def before(self):
        self.step.genStep('Click button "%s" to switch to inbound mode.' % self.report.el['button inbound'])
        sec_shp_ctn = self.report.be.icon(attr=self.report.el['icon shaper_mode']).xpath
        self.report.be.button(ui_name=self.report.el['button inbound'], section=sec_shp_ctn).click(1)
    
    def extra(self):
        self.ob_sec1 = self.report.be.icon(attr=self.report.vel['icon ib_btns']).loc
        self.ob_sec2 = self.report.be.icon(attr=self.report.vel['icon shaper_ctn']).loc
        self.add_shaper = self.report.be.button(ui_name=self.report.vel['button def_add_shaper'], section=self.ob_sec1)
        self.del_shaper = self.report.be.button(ui_name=self.report.vel['button def_del_shaper'], section=self.ob_sec1)
        self.shaper_name = self.report.be.select(ui_name=self.report.vel['select shaper_name'], section=self.ob_sec1)
    
    def config(self):
        self.add_shaper.click()
        self.report.vtb = self.report.tb(table=self.ob_sec2)
        self.report.vtb.set(row=1, value=[None, genRandomChar('alphabet', 8), random.randint(1,10), random.randint(1,100), None, random.randint(1, 100), random.randint(1, 100), None, random.randint(1, 100), random.randint(1, 100)])
    
    def getSettings(self):
        settings = []
        settings.append(self.shaper_name.options)
        settings.append(self.ob_sec2.text)
        return settings
    
    def test_ShaperTabInboundEditCancel(self):
        self.gmsEditCancelTemp()
