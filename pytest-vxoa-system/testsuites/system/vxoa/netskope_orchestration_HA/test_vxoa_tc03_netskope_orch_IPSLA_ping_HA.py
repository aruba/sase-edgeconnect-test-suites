import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch_HA,
    pytest.mark.test_vxoa_tc03_netskope_orch_IPSLA_ping_HA
]
class test_vxoa_tc03_netskope_orch_IPSLA_ping_HA(SystemNetskopeOrchTemp, TestCase):
    """
    Netskope ping IPSLA verification with default setting with HA.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +
    """
    def test_vxoa_tc03_netskope_orch_IPSLA_ping_HA(self):
        self.get_discovered_netskope_ips(appliances=self.HA_apps, expected=True)
        self.configure_netskope_ipsla(source_int=self.loopback_orch_label)
        time.sleep(100)
        self.check_ipsla_state(sp=self.sp1, expected_status="Up")
        self.check_ipsla_state(sp=self.sp2, expected_status="Up")

        AuditLog = self.get_audit_log(duration=10)
        self.verify_netskope_IPSLA_auditlog(AuditLog)
        self.enable_netskope_ipsla(enable=False)
        time.sleep(300)
        AuditLog = self.get_audit_log(duration=10)
        self.verify_netskope_IPSLA_removal_auditlog(AuditLog)