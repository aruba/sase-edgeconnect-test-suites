import pytest
import lab_credentials
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_07_cert_enrollment_with_improper_authentication
]
class test_vxoa_07_cert_enrollment_with_improper_authentication(system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA ID:VXOA-75647
    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.5.1
    Description: Attempt to enroll a certificate with improper authentication
    Test Steps:
        1. Change the username or password to wrong one in EST server profile.
        2. Verify appliance can’t enroll a certificate using this EST server.

    """
    def init(self):
        self.label = "autoTC07ee"+str(random.randint(1, 100))

    def test_vxoa_07_cert_enrollment_with_improper_authentication(self):
        self.step.genStep("Configure invalid username & password in EST Server profile")
        self.create_est_server(session=self.est_server, user="userest", password=lab_credentials.get('lab_password') + "-invalid", modify=True)
        self.step.genStep("Verify appliances cannot enroll certificate using EST server")
        self.create_end_entity_profile(label=self.label, est_servers=[self.est_hostname])
        time.sleep(30)
        self.step.genStep("Verify End Entity Profile creation in audit log.")
        assert_true(self.verify_audit_log(label=self.label))
        time.sleep(60)
        for id in self.nepk_list:
            try:
                assert_false(self.verify_appiance_end_entity_cert(label=self.label, id=id))
            except Exception:
                self.step.genStep("Appliance not enrolled certificate as expected")
        self.step.genStep("Verify appropriate alarm generated ")
        for id in self.nepk_list:
            response = postGmsRestSession(GmsRestURL.APPLIANCE_ALARM_VIEW_ALL_10000, {"nePks": [id]})
            self.step.genInfo("ALARMS Response: \n {}".format(response))
            for alarm in response:
                if alarm["source"] == self.label:
                    if (alarm["severity"] == "CRITICAL") and alarm['name'] == "end_cert_est_enroll_failed":
                        self.step.genInfo("Alarm generated in appliance for EST cert enrollment failure in "
                                          "appliance {}".format(id))
                    else:
                        assert_false("Alarm verification failed")

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[07] TEARDOWN: Delete End-Entity profile {}".format(self.label))
            self.delete_end_entity_profile(label=self.label)
            self.step.genStep("Configuring valid credentials in EST server profile")
            self.create_est_server(session=self.est_server, user="estuser", password=lab_credentials.get('lab_password'), modify=True)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)

