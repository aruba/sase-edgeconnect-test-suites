import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgnat,
    pytest.mark.TestTgNatSearch
]
class TestTgNatSearch(TGTableSearchTemp, unittest.TestCase):
    """
    Sel-826:Verify the function of "Search" field works well.
    author: bdong
    """
    
    def init(self):
        self.temp = self.tg.el['link tn_nat']
        self.tgel = self.tg.be.el['gms_templates_nat']
        self.tg.tb(index=self.tgel['table hdr_pri'])
        
    def before(self):
        self.step.genStep('Click icon of "Advanced Setings".')
        ctn_sec = self.tg.be.icon(attr=self.tgel['icon ctn_sec']).xpath
        self.tg.be.icon(attr=self.tgel['icon adv_btn'], section=ctn_sec).click(1)
        
        self.step.genStep('Click button "%s".' % self.tgel['button add_rule'])
        btn_add_rule = self.tg.be.button(ui_name=self.tgel['button add_rule'], section=ctn_sec)
        btn_add_rule.click(0.5)
        
    def test_TgNatSearch(self):
        self.tgTableSearchTemp()
