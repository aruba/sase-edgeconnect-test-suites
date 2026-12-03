import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_tunnelstab_edit_monuser
]
class TestTunnelstabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in tunnels tab.
    author: zzhou
    """
    def init(self):
        self.report = TunnelsTab()

    def test_TunnelstabEditMonuser(self):
        self.reportEditMonUserTemp()
