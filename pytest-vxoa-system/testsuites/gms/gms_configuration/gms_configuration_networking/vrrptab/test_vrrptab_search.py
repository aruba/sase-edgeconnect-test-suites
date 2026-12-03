import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.vrrptab,
    pytest.mark.test_vrrptab_search
]
class TestVRRPTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly in VRRP tab.
    author: rwei
    """
    def init(self):
        self.report = VRRPTab()
        
    def before(self):
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        spsessions = [ApplianceSession(x) for x in self.sps]
        list(map(lambda x: assert_true(setSystemMode(x, 'router')), spsessions))
        list(map(lambda x: x.close(), spsessions))
        spsessions2 = [ApplianceSession(x) for x in self.sps]
        list(map(lambda x: x.execute("interface wan0 vrrp %s ip %s" % (random.randint(1,255), genIpAddr()[0])), spsessions2))
        list(map(lambda x: x.close(), spsessions2))
        self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
        self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        self.report.waitProgressBarInvisiable()
    
    def test_VRRPTabSearch(self):
        self.reportSearchTemp(False)
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsessions = [ApplianceSession(x) for x in self.sps]
            list(map(lambda x: assert_true(setSystemMode(x, 'bridge')), spsessions))
            list(map(lambda x: x.close(), spsessions))
