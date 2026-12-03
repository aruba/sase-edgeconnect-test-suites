import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_export
]

class TestSaasoptimizationtabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: zzhou
    """
    def init(self):
        self.report = SaasoptimizationTab()
        self.file_name = 'saasOptimizationConfigReport-%m-%d-%Y.csv'
        self.file_title = 'SaaS-OptimizationConfiguration Report'
        
    def before(self):
        self.spa = ApplianceSession(ApMgmGlobals.getAppliance())
        self.spa.execute("saas enable")
        self.other_app = ApplianceSession(ApMgmGlobals.getOtherAppliance())
        self.other_app.execute("saas enable") 
    
    def after(self):
        self.spa.execute("saas disable")
        self.spa.close()
        self.other_app.execute("saas disable") 
        self.other_app.close()
        
    def test_SaasoptimizationtabExport(self):
        self.reportExportTemp(config_req=False)

