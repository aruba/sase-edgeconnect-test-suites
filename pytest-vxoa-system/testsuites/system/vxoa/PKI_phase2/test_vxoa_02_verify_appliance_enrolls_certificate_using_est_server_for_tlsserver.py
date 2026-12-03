import pytest
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_02_verify_appliance_enrolls_certificate_using_est_server_for_tlsserver
]
class test_vxoa_02_verify_appliance_enrolls_certificate_using_est_server_for_tlsserver\
            (system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA ID:VXOA-75642
    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.5.1
    Description: Verify that appliances can successfully enroll a new certificate using an EST server
        when purpose is TLS Server.
    Test Steps:
            1. From the “Appliance End Entity Profiles” section Add Profile with the purpose field TLS server
            2. Select the EST Server that was configured and Save and wait for few seconds.
            3. Verify audit log for the End-entity profile creation.
            4. Verify appliance has got enrolled the certificate from the EST server.
            5. Verify appliance log using cli "show log-list"

    """
    def init(self):
        self.label = "autoTC02ee"+str(random.randint(1, 100))

    def test_vxoa_02_verify_appliance_enrolls_certificate_using_est_server_for_tlsserver(self):
        self.create_end_entity_profile(label=self.label, est_servers=[self.est_hostname], purpose="tls_server")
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
            self.step.genInfo("TESTCASE[02] TEARDOWN: Delete End-Entity profile {}".format(self.label))
            self.delete_end_entity_profile(label=self.label)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)

