import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_max_rule
]
class TestNatPolicyMaxRule(VxoaPolicyMaxRuleTemp, unittest.TestCase):
    """
    sel-766:Verify max entries can be applied.
    author: bdong
    """
    def init(self):
        self.page = Nat()
        self.max_rules = applianceGet(RestURL.SCALARS)['maxNatMapEntries']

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
        
    def test_natpolicy_max_rule(self):
        self.vxoaPolicyMaxRuleTemp()
