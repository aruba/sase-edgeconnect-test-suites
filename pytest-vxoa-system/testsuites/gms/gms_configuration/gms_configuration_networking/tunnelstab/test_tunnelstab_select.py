import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_TunnelstabSelect
]
class TestTunnelstabSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify the table in tunnels tab when selecting different appliances.
    author: bdong
    """
    def init(self):
        self.report = TunnelsTab()
        
    def test_TunnelstabSelect(self):
        self.reportSelAppliancesTemp()
