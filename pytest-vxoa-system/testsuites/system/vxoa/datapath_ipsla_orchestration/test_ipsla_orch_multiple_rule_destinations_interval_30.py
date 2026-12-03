import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_orch,
    pytest.mark.test_ipsla_orch_multiple_rule_destinations_interval_30
]
class TestIpslaOrchMultipleRuleDestinationsInterval30(SystemVxoaIPSLAOrchTemp,TestCase):
    """
    VXOA-30993: IP SLA_Orchestration_add rule with multiple IPSLA rule destinations; keep-alive/up threshold/down threshold/interval = 1/1/30/30 sec
    author: jli
    """

    def init(self):
        self.interval = self.drive_data['interval'][1]
        self.destination = lab_credentials.get('ipsla_host') + ",www.gmail.com"
        self.monitor_interface = "MPLS"

    def before(self):
        pass

    def after(self):
        pass

    def test_IpslaOrchMultipleRuleDestinationsInterval30(self):
        self.systemVxoaIPSLAOrchTemp()
