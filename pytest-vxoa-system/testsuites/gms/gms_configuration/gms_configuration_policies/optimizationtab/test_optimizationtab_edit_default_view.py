import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_edit_default_view
]
class TestOptimizationTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Edit dialog in Optimization Policy tab.
    author: rwei
    """
    def init(self):
        self.report = OptimizationTab()
        self.report.vel = self.report.be.el['vxoa_conf_opt']
        self.exp_btn_status = {self.report.vel['button def_add_map']:True, self.report.vel['button def_del_map']:False, 
                               self.report.vel['button def_rename_map']:True, self.report.vel['button def_add_entry']:True}
        
    def test_OptimizationTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
