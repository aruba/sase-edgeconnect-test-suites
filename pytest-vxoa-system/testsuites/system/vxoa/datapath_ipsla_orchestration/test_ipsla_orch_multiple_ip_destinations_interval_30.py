import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_orch,
    pytest.mark.test_ipsla_orch_multiple_ip_destinations_interval_30
]
class TestIpslaOrchMultipleIPDestinationsInterval30(SystemVxoaIPSLAOrchTemp,TestCase):
    """
    VXOA-31008: IP SLA_Orchestration_add rule with multiple ip addresses; keep-alive/up threshold/down threshold/interval = 1/1/30/30 sec
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.destination = (lab_credentials.get('ip_0385') + "," + lab_credentials.get('ip_0147'))
        self.monitor_interface = "MPLS"

    def before(self):
        pass

    def after(self):
        pass

    def test_IpslaOrchMultipleIPDestinationsInterval30(self):
        self.systemVxoaIPSLAOrchTemp()
