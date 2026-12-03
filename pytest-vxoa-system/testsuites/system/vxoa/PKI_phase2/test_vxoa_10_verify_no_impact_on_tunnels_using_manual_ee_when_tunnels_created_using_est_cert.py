import pytest
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_10_verify_no_impact_on_tunnels_using_manual_ee_when_tunnels_created_using_est_cert
]
class test_vxoa_10_verify_no_impact_on_tunnels_using_manual_ee_when_tunnels_created_using_est_cert(system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA ID:VXOA-75650
    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.5.1
    Description: If the existing IP-Sec tunnels are using manually generated EE certs, then adding new certs using
        EST profile and creating new tunnels should not have any effect on the existing ones.
    Test Steps:
        1. Generate EE certs on through clear-pass server manually and upload these certs to the appliances
         (Download CST, Sign the CSR on clearpass server, Export Certificate, finally, Upload the certificate chain.
        2. Using these certs to create tunnels manually between the appliances.
        3. Adding the new certs using EST profile.
        4. Using the new certs to create IPSec tunnels.
        5. Verify the new tunnels work well and old the tunnels work well too.
    """
    def init(self):
        self.label = "autoTC10ee"+str(random.randint(1, 100))
        self.nepk_id = self.nepk_list[0]
        self.ca_session = self.tgs_info[1]['tgsess']

    def test_vxoa_10_verify_no_impact_on_tunnels_using_manual_ee_when_tunnels_created_using_est_cert(self):
        self.Setup_CA(self.ca_session)
        for i, nepk in enumerate(self.nepk_list):
            self.generate_csr_for_appliance(nepk, label=self.default_labels[i], common_name=self.default_cn[i],
                                            san=self.san)
        time.sleep(60)
        for label, sp in zip(self.default_labels, self.spsessions):
            self.sign_csr_and_upload(self.ca_session, label, appliance=sp.hostname)
        self.add_ipsec_tunnel(self.sps)
        self.step.genInfo("Verifying tunnels are up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)
        self.create_end_entity_profile(label=self.label, est_servers=[self.est_hostname])
        time.sleep(30)
        self.step.genStep("Verify End Entity Profile creation in audit log.")
        assert_true(self.verify_audit_log(label=self.label))
        time.sleep(60)
        for nepk in self.nepk_list:
            assert_true(self.verify_appiance_end_entity_cert(label=self.label, id=nepk))
        for sp in self.spsessions:
            assert_true(self.verify_appliance_log(profile=self.label, session=sp))
        self.wan_ips = [self.sp0_wan1_ip, self.sp1_wan1_ip]
        self.add_ipsec_tunnel(self.sps, certs=[self.label], alias=["a2bnew", "b2anew"], est=True)
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 2, loops=30)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[10] TEARDOWN: Delete End-Entity profile {}".format(self.label))
            self.delete_end_entity_profile(label=self.label)
            self.deleteTunnels(self.sps)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)

