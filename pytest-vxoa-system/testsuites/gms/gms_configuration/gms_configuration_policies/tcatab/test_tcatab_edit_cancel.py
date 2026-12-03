import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.test_tcatab_edit_cancel
]
class TestTCATabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in TCA tab works well.
    author: yizhang
    """
    def init(self):
        self.report = TCATab()
        self.report.vel = self.report.be.el['vxoa_conf_threshold_crossing_alert']
    
    def extra(self):
        self.report.vtb = self.report.tb(table=self.edit_section)
    
    def config(self):
        self.report.vtb.set(row=2, value=[None, random.randint(1,1000000), random.randint(1,1000000), random.randint(1,100), random.choice([True, False]), random.randint(1,1000000), random.randint(1,1000000), random.randint(1,100), random.choice([True, False])])
    
    def getSettings(self):
        settings = []
        settings.append(sorted(self.report.vtb.data()))
        return settings
        
    def test_TCATabEditCancel(self):
        self.gmsEditCancelTemp()
