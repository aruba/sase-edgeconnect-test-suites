import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_edit_default_view
]
class TestSaasoptimizationTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Edit dialog in SaaS Optimization Tab tab.
    author: rwei
    """
    def init(self):
        self.report = SaasoptimizationTab()
        self.report.vel = self.report.be.el['vxoa_conf_saasopt']
        self.def_keys = ['checkbox def_', 'inputbox def_', 'text def_rtt_calc_int_hint']
        
    def test_SaasoptimizationTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
