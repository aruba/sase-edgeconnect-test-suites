import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch,
    pytest.mark.test_vxoa_tc09_netskope_orch_verify_association_removal,
    pytest.mark.netskope_orch_sanity
]
class test_vxoa_tc09_netskope_orch_verify_association_removal(SystemNetskopeOrchTemp, TestCase):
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

    def test_vxoa_tc09_netskope_orch_verify_association_removal(self):

        self.step.genInfo("########### Remove Netskope Association from All Appliances "
                          "#############")
        self.associate_appliance_to_netskope(remove_all=True)
        time.sleep(120)

        self.step.genInfo(" ########### Verify Netskope Association Removal Audit Log "
                          "##############")
        AuditLog = self.get_audit_log(duration=10)
        self.verify_netskope_association_removal_auditlog(AuditLog)
        self.step.genInfo(" ######### Check No Critical Alarms are raised ##########")
        assert_true(self.check_no_critical_alarms_generated() == 0, "Critical Alarm Raised")




        
