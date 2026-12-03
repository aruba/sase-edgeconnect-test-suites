import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.bgptab,
    pytest.mark.test_bgptab_select_appliance
]
class TestBgpTabSelectAppliance(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Bgp Tab is displayed correctly when selecting different appliances.
    author: zzhou
    """
    def init(self):
        self.report = BgpTab()
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        
    def before(self):
        self.spsessions[0].execute("bgp disable")
        self.spsessions[0].execute(("bgp router-id " + lab_credentials.get('ip_0013')))
        self.spsessions[0].execute("bgp enable")
        self.spsessions[1].execute("bgp disable")
        self.spsessions[1].execute(("bgp router-id " + lab_credentials.get('ip_0013')))
        self.spsessions[1].execute("bgp enable")
        
    def restore(self):
        self.spsessions[0].execute("bgp disable")
        self.spsessions[0].execute(("bgp router-id 0.0.0.0"))
        self.spsessions[1].execute("bgp disable")
        self.spsessions[1].execute(("bgp router-id 0.0.0.0"))
        self.spsessions[0].close()
        self.spsessions[1].close()

    def test_BgpTabSelectAppliance(self):
        self.reportSelAppliancesTemp()
