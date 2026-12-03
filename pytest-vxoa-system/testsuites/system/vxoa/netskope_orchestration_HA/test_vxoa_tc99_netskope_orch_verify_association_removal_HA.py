import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch_HA,
    pytest.mark.test_vxoa_tc09_netskope_orch_verify_association_removal_HA
]
class test_vxoa_tc09_netskope_orch_verify_association_removal_HA(SystemNetskopeOrchTemp, TestCase):
    """
    Verify Netskope Association  & corresponding Audit Log
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEPS:
    1. Remove Netskope Association from All Appliances.
    2. Verify Netskope Association Removal Audit Log
    3. Check No Critical Alarms are raised
    """
    def test_vxoa_tc09_netskope_orch_verify_association_removal_HA(self):

        self.step.genInfo("########### Remove Netskope Association from All Appliances "
                          "#############")
        self.associate_appliance_to_netskope(remove_all=True)
        time.sleep(200)

        self.step.genInfo(" ########### Verify Netskope Association Removal Audit Log "
                          "##############")
        AuditLog = self.get_audit_log(duration=10)
        self.verify_netskope_association_removal_auditlog(AuditLog)

        self.associate_appliance_to_netskope()
        time.sleep(100)





        
