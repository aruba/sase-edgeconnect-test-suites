import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_search
]
class TestNatPolicySearch(VxoaTableSearchTemp, unittest.TestCase):
    """
    sel-763: Verify the function of "Search" field works well.
    author: bdong
    """
    def init(self):
        self.page = Nat()
        self.natel = dict(list(self.page.el.items())+list(self.page.ens.items()))
        
    def before(self):
        self.step.genStep('Click icon of "Advanced Setings".')
        time.sleep(30)
        ctn_sec = self.page.be.icon(attr=self.natel['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.natel['icon adv_btn'], section=ctn_sec).click(1)
        
        self.step.genStep('Click button "%s".' % self.natel['button add_rule'])
        btn_add_rule = self.page.be.button(ui_name=self.natel['button add_rule'], section=ctn_sec)
        btn_add_rule.click(0.5)
        btn_add_rule.click(0.5)
        
    def test_natpolicy_search(self):
        self.vxoaTableSearchTemp()
