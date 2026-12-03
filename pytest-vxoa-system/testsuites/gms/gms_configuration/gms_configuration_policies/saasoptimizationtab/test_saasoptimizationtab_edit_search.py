import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_edit_search
]

class TestSaasoptimizationtabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify the function of button 'Search' in saas-optimization tab after click edit.
    author: zzhou
    """
    def init(self):
        self.report = SaasoptimizationTab()
        self.report.vel = self.report.be.el['vxoa_conf_saasopt']
        self.search_column = self.report.vel['table hdr_appname']
       
    def before(self):
        self.spa = ApplianceSession(ApMgmGlobals.getAppliance())
        self.spa.execute("saas enable")
        time.sleep(10)
        
    def restore(self):
        self.spa.execute("saas disable")
        self.spa.close()
        
    def test_saasoptimizationtab_edit_search(self):
        self.reportEditSearchTemp()
