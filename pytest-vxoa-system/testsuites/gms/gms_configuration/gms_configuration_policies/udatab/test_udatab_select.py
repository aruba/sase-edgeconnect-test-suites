import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.udatab,
    pytest.mark.test_udatab_select
]
class TestUDATabSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify 'User Defined Applications' tab is displayed correctly when selecting different appliances.
    author: yizhang
    """
    def init(self):
        self.report = UDATab()
    
    def config(self):
        el = self.tg.be.el['gms_templates_uda']
        self.tg.be.button(ui_name=el['button add_rule']).click()
        self.tg.tb.set(value=[random.randint(1000,50000)/10*10, genRandomChar('alphabet', 8), 'tcp', '%s.0.0.0/8' % random.randint(1,126), 
                      '%s.%s.0.0/16' % (random.randint(1,126), random.randint(0,255)), random.randint(0,65535), 'any', 'any'])
        self.tg.be.radiobutton(ui_name=el['radiobutton replace'], axes='preceding-sibling', ignore_hidden=True).set(True)
        
    def restore(self):
        self.tg.tb.delete()
        
    def test_UDATabSelect(self):
        self.reportSelAppliancesTemp(True)
