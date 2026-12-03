import pytest
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_06_verify_est_enrollment_when_modyfying_EST_server_and_EE_profile
]
class test_vxoa_06_verify_est_enrollment_when_modyfying_EST_server_and_EE_profile\
            (system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA ID:VXOA-75646
    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.5.1
    Description: (1)Verify that if the EST server profile for EE profile is modified or EE profile are
                modified, then EC will attempt a fresh enrollment/re-enrollment using the new
                profile, in case if there is not certificate present already.
                (2)Verify that tunnel should come up if the EE cert is renewed with a change
    Test Steps:
        1. Configure an EST server and CAs to make sure the appliances get correct certificates from EST server.
        2. Modify EST server profile and delete the certificate on one appliance.
        3. Verify EC will attempt a fresh enrollment using the new profile.
        4. Verify tunnels are still up after the new enrollment.
        5. Modify EE profile and delete the certificate on one appliance.
        6. Verify EC wil attempt a fresh enrollment using the new profile.
        7. Verify tunnels are still up after the new enrollment.
    """
    def init(self):
        self.label = "autoTC06ee"+str(random.randint(1, 100))
        self.alg = "ecdsa_secp256r1_with_sha256"

    def test_vxoa_06_verify_est_enrollment_when_modyfying_EST_server_and_EE_profile(self):
        self.create_end_entity_profile(label=self.label, est_servers=[self.est_hostname])
        time.sleep(30)
        self.step.genStep("Verify End Entity Profile creation in audit log.")
        assert_true(self.verify_audit_log(label=self.label))
        time.sleep(60)
        for id in self.nepk_list:
            assert_true(self.verify_appiance_end_entity_cert(label=self.label, id=id))
        for sp in self.spsessions:
            assert_true(self.verify_appliance_log(profile=self.label, session=sp))
        self.add_ipsec_tunnel(self.sps, certs=[self.label], est=True)
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)
        self.step.genStep("Modify EST Server profile in GMS by changing the retry interval to 60")
        self.create_est_server(session=self.est_server, retry_interval=60, modify=True)
        self.delete_appliance_end_entity_certs(appliance_id=self.nepk_list[0], label=self.label)
        time.sleep(60)
        self.step.genStep("Verify the appliance {} attempts a fresh enrollment using the new EST server"
                          "profile.".format(self.nepk_list[0]))
        assert_true(self.verify_appiance_end_entity_cert(label=self.label, id=self.nepk_list[0]))
        self.step.genStep("Verify tunnels are still up on the appliances after modifying EST server profile")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)
        self.step.genStep("Modify End-Entity profile in GMS by changing the algorithm")
        self.create_end_entity_profile(label=self.label, est_servers=[self.est_hostname], modify=True, attrs=self.alg)
        self.delete_appliance_end_entity_certs(appliance_id=self.nepk_list[0], label=self.label)
        time.sleep(60)
        self.step.genStep("Verify the appliance {} attempts a fresh enrollment using the modified End-Entity "
                          "profile.".format(self.nepk_list[0]))
        assert_true(self.verify_appiance_end_entity_cert(label=self.label, id=self.nepk_list[0]))
        self.step.genStep("Verify tunnels are still up on the appliances after modifying End-Entity profile")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[06] TEARDOWN: Delete End-Entity profile {}".format(self.label))
            self.delete_end_entity_profile(label=self.label)
            self.deleteTunnels(self.sps)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)

