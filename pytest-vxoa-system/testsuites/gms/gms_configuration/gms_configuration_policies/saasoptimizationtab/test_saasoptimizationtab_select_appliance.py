import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_select_appliance
]

class TestSaasoptimizationtabSelectAppliance(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify the data in Saasoptimization Tab is correct when we select different appliances
    author: zzhou
    """

    def init(self):
        self.report = SaasoptimizationTab()

    def before(self):
        self.spa = ApplianceSession(ApMgmGlobals.getAppliance())
        self.spa.execute("saas enable")
        self.spa.close()
        
        self.spb = ApplianceSession(ApMgmGlobals.getOtherAppliance())
        self.spb.execute("saas enable")
        self.spb.close()

    def test_SaasoptimizationTabSelectAppliance(self):
        
        self.reportSelAppliancesTemp(config_req=False)
                
    def tearDown(self):
        try:
            self.spa = ApplianceSession(ApMgmGlobals.getAppliance())
            self.spa.execute("saas disable")
            self.spa.close()
            
            self.spb = ApplianceSession(ApMgmGlobals.getOtherAppliance())
            self.spb.execute("saas disable")
            self.spb.close()
            
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


        
