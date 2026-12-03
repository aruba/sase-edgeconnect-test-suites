import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch,
    pytest.mark.test_vxoa_tc04_netskope_orch_IPSLA_ping
]
class test_vxoa_tc04_netskope_orch_IPSLA_ping(SystemNetskopeOrchTemp, TestCase):
    """
    Netskope ping IPSLA verification with default setting
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEPS:

    1. Get the The Discovered POP IPs.
    2. Enable Netskope IPSLA with Loopback Orch Labela as Source Interface.
    3. Check if all IPSLA comes UP.
    4. Capture Audit Log for last 10 Mins.
    5. Verify if Netskope IPSLA Audit Log is Present
    6. Disable Netskope IPSLA.
    7. Capture Audit Log for last 10 Mins.
    8. Verify if Netskope IPSLA Removal Audit Log is Present.
    """

    def test_vxoa_tc04_netskope_orch_IPSLA_ping(self):
        self.step.genStep("######### Get the The Discovered POP IPs #############")
        self.get_discovered_netskope_ips(appliances=self.HA_apps, expected=True)

        self.step.genStep("######### Enable Netskope IPSLA with Loopback Orch Labela as Source  "
                          "Interface #############")
        self.configure_netskope_ipsla(source_int=self.loopback_orch_label)

        self.step.genStep("######### Check if all IPSLA comes UP #############")
        self.check_ipsla_state(sp=self.sp1, expected_status="Up")
        time.sleep(100)

        self.step.genStep("######### Capture Audit Log for last 10 Mins #############")
        AuditLog = self.get_audit_log(duration=10)

        self.step.genStep("######### Verify if Netskope IPSLA Audit Log is Present ###########")
        self.verify_netskope_IPSLA_auditlog(AuditLog)

        self.step.genStep("######### Disable Netskope IPSLA ###########")
        self.enable_netskope_ipsla(enable=False)
        time.sleep(200)

        self.step.genStep("######### Capture Audit Log for last 10 Mins #############")
        AuditLog = self.get_audit_log(duration=10)

        self.step.genStep("######### Verify if Netskope IPSLA Removal Audit Log is Present "
                          "###########")
        self.verify_netskope_IPSLA_removal_auditlog(AuditLog)

    def tearDown_Case ():
        self.step.genStep("######### Disable Netskope IPSLA ###########")
        self.enable_netskope_ipsla(enable=False)