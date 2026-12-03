import pytest
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_09_verify_when_appliance_unreachable_during_est_enrollment
]
class test_vxoa_09_verify_when_appliance_unreachable_during_est_enrollment(system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA ID:VXOA-75649
    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.5.1
    Description: Appliance becomes unreachable during the EST enrollment
    Test Steps:
        1. Make appliance is unreachable during the EST enrollment- reboot the appliance.
        2. Verify appliance can be enrollment successfully after appliance come back.
    """
    def init(self):
        self.label = "autoTC09ee"+str(random.randint(1, 100))
        self.nepk_id = self.nepk_list[0]

    def test_vxoa_09_verify_when_appliance_unreachable_during_est_enrollment(self):
        self.create_end_entity_profile(label=self.label, est_servers=[self.est_hostname])
        self.step.genStep("Reboot the appliance {} before EST enrollment".format(self.spsessions[0].hostname))
        self.rebootAppliance(self.spsessions[0])
        self.step.genStep("Verify End Entity Profile creation in audit log.")
        assert_true(self.verify_audit_log(label=self.label))
        self.step.genStep("Verify the appliance {} enrolled successfully after the "
                          "reboot".format(self.spsessions[0].hostname))
        time.sleep(150)
        assert_true(self.verify_appiance_end_entity_cert(label=self.label, id=self.nepk_id))
        assert_true(self.verify_appliance_log(profile=self.label, session=self.spsessions[0]))

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[09] TEARDOWN: Delete End-Entity profile {}".format(self.label))
            self.delete_end_entity_profile(label=self.label)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)
