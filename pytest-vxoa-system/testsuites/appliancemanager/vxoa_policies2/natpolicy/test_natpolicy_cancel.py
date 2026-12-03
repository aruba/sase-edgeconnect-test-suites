import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_cancel
]
class TestNatPolicyCancel(VxoaPolicyCancelTemp, unittest.TestCase):
    """
    sel-764:Verify the function of button "Cancel" works well.
    author: bdong
    """
    def init(self):
        self.page = Nat()
        self.map_btn_attr = self.page.el['icon map_btns']
        self.add_rule_attr = self.page.el['icon ctn_sec']
        self.apply_btn_attr = self.page.el['icon ctn_apply']
        self.add_map_attr = self.page.el['icon create_map_sec']
        self.rnm_map_attr = self.page.el['icon rnm_map_sec']
        self.del_map_attr = self.page.el['icon del_map_sec']
        
    def before(self):
        self.step.genStep('Click icon of "Advanced Setings".')
        time.sleep(30)
        ctn_sec = self.page.be.icon(attr=self.page.el['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.page.el['icon adv_btn'], section=ctn_sec).click(1)
        
    def after(self):
        self.step.genStep('Disable NAT policy.')
        spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        disableNATPolicy(spsession, '10')
        spsession.close()
        
    def test_natpolicy_cancel(self):
        self.vxoaPolicyCancelTemp()
