import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_TunnelstabPtSelect
]
class TestTunnelstabPtSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Sel-1411:Verify passthrough table in tunnels tab when selecting different appliances.
    author: bdong
    """
    def init(self):
        self.report = TunnelsTab()

    def before(self):
        self.step.genStep('Switch to passthrough tunnel table.')
        self.report.be.button(ui_name=self.report.el['button def_passthrough']).click(2)
        
    def test_TunnelstabPtSelect(self):
        self.reportSelAppliancesTemp()
