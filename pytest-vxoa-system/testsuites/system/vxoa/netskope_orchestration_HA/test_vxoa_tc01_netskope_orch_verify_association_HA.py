import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch_HA,
    pytest.mark.systemtest_netskope_orch_mini_HA,
    pytest.mark.test_vxoa_tc01_netskope_orch_verify_association_HA
]
class test_vxoa_tc01_netskope_orch_verify_association_HA(SystemNetskopeOrchTemp, TestCase):
    """
    Verify Netskope Association & corresponding Audit Log with HA
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEPS:

    1. Associate Netskope to All Appliances
    2. Capture Audit Log for last 10 Mins
    3. Verify if Netskope Association Audit Log is Present
    4. Create a Loopback interfaces thru' Orchestrartion
    """

    def test_vxoa_tc01_netskope_orch_verify_association_HA(self):
        #time.sleep(300)
        self.step.genInfo("########### Associate Netskope to All Appliances #############")
        self.associate_appliance_to_netskope()
        time.sleep(300)

        self.step.genStep("######## Capture Audit Log for last 10 Mins #############")
        AuditLog = self.get_audit_log(duration=30)

        self.step.genStep("######### Verify if Netskope Association Audit Log is Present "
                          "###########")
        self.verify_netskope_association_auditlog(AuditLog)





        
