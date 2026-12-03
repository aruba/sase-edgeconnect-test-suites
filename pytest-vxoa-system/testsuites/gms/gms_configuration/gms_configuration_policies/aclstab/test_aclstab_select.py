import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.aclstab,
    pytest.mark.test_aclstab_select
]
class TestACLSTabSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Access Lists report is displayed correctly when selecting different appliances.
    author: yizhang
    """
    def init(self):
        self.report = ACLSTab()
        
    def config(self):
        el = self.tg.be.el['gms_template_acls']
        time.sleep(3)
        self.tg.be.button(ui_name=el['button add_rule']).click()
        self.tg.be.radiobutton(ui_name=el['radiobutton replace'], axes='preceding-sibling', ignore_hidden=True).set(True)
    
    def restore(self):
        self.tg.switchTempGroup(self.groupname)
        self.tg.tb.delete()
    
    def test_ACLSTabSelect(self):
        self.reportSelAppliancesTemp(True)
