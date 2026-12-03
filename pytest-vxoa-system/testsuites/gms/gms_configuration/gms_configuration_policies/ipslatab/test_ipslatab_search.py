import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.tcatab,
    pytest.mark.TestIpslatabSearch
]
class TestIpslatabSearch(ReportSearchTemp,unittest.TestCase):
    """
    GMS-10611: Verify "Search" field can filter correctly.
    author: yizhang
    """
    def init(self):
        self.report = IpslaTab()
    
    def before(self):
        self.cmds = self.drive_data['cmds']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        for sess in self.spsessions:
            list(map(lambda x: sess.execute(x), self.cmds))
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitProgressBarInvisiable()
    
    def test_IpslatabSearch(self):
        self.reportSearchTemp()
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            list(map(lambda x: deleteIpslaRules(x), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            Sel().quit()
