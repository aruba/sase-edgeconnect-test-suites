import pytest
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_01_verify_appliance_enrolls_certificate_using_est_server
]
class test_vxoa_01_verify_appliance_enrolls_certificate_using_est_server(system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA ID:VXOA-75641
    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.5.1
    Description: Verify that appliances can successfully enroll a new certificate using an EST server(purpose sdwan)
    Test Steps:
            1. From the “Appliance End Entity Profiles” section Add Profile with the purpose field SD-WAN
            2. Select the EST Server that was configured and Save and wait for few seconds.
            3. Verify audit log for the End-entity profile creation.
            4. Verify appliance has got enrolled the certificate from the EST server.
            5. Verify appliance log using cli "show log-list"
    """
    def init(self):
        self.label = "autoTC01ee"+str(random.randint(1, 100))

    def test_vxoa_01_verify_appliance_enrolls_certificate_using_est_server(self):
        self.create_end_entity_profile(label=self.label, est_servers=[self.est_hostname])
        time.sleep(30)
        self.step.genStep("Verify End Entity Profile creation in audit log.")
        assert_true(self.verify_audit_log(label=self.label))
        time.sleep(60)
        for id in self.nepk_list:
            assert_true(self.verify_appiance_end_entity_cert(label=self.label, id=id))
        for sp in self.spsessions:
            assert_true(self.verify_appliance_log(profile=self.label, session=sp))

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[01] TEARDOWN: Delete End-Entity profile {}".format(self.label))
            self.delete_end_entity_profile(label=self.label)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)

