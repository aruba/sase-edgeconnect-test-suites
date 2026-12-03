import pytest
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random
import re

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_08_verify_logs_alarm_when_est_server_unreachable
]
class test_vxoa_08_verify_logs_alarm_when_est_server_unreachable(system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA ID:VXOA-75648
    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.5.1
    Description: Verify that unreachable EST server should generate related error logs
                 Verify that there is an alarm generated, when EST server is unreachable
                 Verify appliance can be enrollment successfully after EST server becomes reachable
    Test Steps:

    """
    def init(self):
        self.label = "autoTC08ee"+str(random.randint(1, 100))

    def test_vxoa_08_verify_logs_alarm_when_est_server_unreachable(self):
        self.step.genStep("Add a firewall rule on appliances to deny communication between the appliance and est server")
        for sp in self.spsessions:
            self.deny_appliance_to_est_server(sps=sp, est_server=self.est_ip)
        self.create_end_entity_profile(label=self.label, est_servers=[self.est_hostname])
        time.sleep(30)
        self.step.genStep("Verify End Entity Profile creation in audit log.")
        assert_true(self.verify_audit_log(label=self.label))
        time.sleep(60)
        self.step.genStep("Verify no End Entity certificate created for appliances.")
        try:
            for id in self.nepk_list:
                assert_false(self.verify_appiance_end_entity_cert(label=self.label, id=id))
        except Exception:
            self.step.genStep("Appliance not enrolled certificate as expected")
        self.step.genStep("Verify /var/log/messages on the appliances when EST server is unreachable")
        for session in self.spsessions:
            applianceCliToShell(session)
            cmd = " grep -i \"connect to {} port {} failed\" /var/log/messages".format(self.est_ip, self.est_port)
            pattern = r"connect to {} port {} failed: Connection timed out".format(self.est_ip, self.est_port)
            response = session.execute(cmd)
            applianceShellToCli(session)
            if not re.search(pattern, response):
                raise Exception("Verifying error message when EST server unreachable failed for the profile "
                                "{} in appliance {}".format(self.label, session.hostname))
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
        self.step.genStep("Delete the firewall rules on the appliances")
        for sp in self.spsessions:
            self.deny_appliance_to_est_server(sps=sp, est_server=self.est_ip, deny=False)
        time.sleep(30)
        self.step.genStep("Verify appliances can be enrolled successfully after EST server becomes reachable")
        for id in self.nepk_list:
            assert_true(self.verify_appiance_end_entity_cert(label=self.label, id=id))
        for sp in self.spsessions:
            assert_true(self.verify_appliance_log(profile=self.label, session=sp))

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[08] TEARDOWN: Delete End-Entity profile {}".format(self.label))
            self.delete_end_entity_profile(label=self.label)
            for sp in self.spsessions:
                self.deny_appliance_to_est_server(sps=sp, est_server=self.est_ip, deny=False)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)
