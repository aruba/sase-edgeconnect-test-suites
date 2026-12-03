import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_mc_def_view
]
class TestNATPolicyMcDefVeiw(VxoaPolicyMcDefViewTemp, unittest.TestCase):
    """
    sel-1252:Verify default view of Match Criteria is right.
    author: yizhang
    """
    def init(self):
        self.page = Nat()
        self.els = dict(list(self.page.el.items()) + list(self.page.ens.items()))
        
        self.step.genStep("Expand the settings by clicking '+ Advanced Settings'.")
        ctn_sec = self.page.be.icon(attr=self.els['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click(1)
        
    def test_natpolicy_mc_def_view(self):
        self.vxoaPolicyMcDefViewTemp()
        
