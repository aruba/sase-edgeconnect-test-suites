import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_TunnelsTabPtSearch
]
class TestTunnelsTabPtSearch(ReportSearchTemp,unittest.TestCase):
    """
    Sel-1414:Verify "Search" field can filter correctly for passthrough tunnels.
    author: bdong
    """
    def init(self):
        self.report = TunnelsTab()
        self.search_column = self.report.el['table pt_pt_tunnel']

    def before(self):
        self.step.genStep('Create default pass through tunnels on appliance A and B.')
        self.spa = ApMgmGlobals.getAppliance()
        self.spb = ApMgmGlobals.getOtherAppliance()
        self.spas = ApplianceSession(self.spa)
        self.spbs = ApplianceSession(self.spb)
        createPtTunnels([self.spas, self.spbs])
        time.sleep(8)

        self.step.genStep('Switch to passthrough tunnel table.')
        self.report.be.button(ui_name=self.report.el['button def_passthrough']).click(2)
    
    def test_TunnelsTabPtSearch(self):
        self.reportSearchTemp()

    def tearDown(self):
        try:
            self.step.genStep('Delete passthrough tunnel and close sessions.')
            self.spas.execute('no interface tunnel ptt1')
            self.spbs.execute('no interface tunnel ptt2')
            self.spas.close()
            self.spbs.close()

            if self.config_req:
                self.step.genStep("Restore the settings.")
                self.report.be.text(ui_name=self.report.el['text def_link_template']).click(10)
                self.restore()
                self.tg.applyTemp(self.tg.activeTemplate())
                self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


