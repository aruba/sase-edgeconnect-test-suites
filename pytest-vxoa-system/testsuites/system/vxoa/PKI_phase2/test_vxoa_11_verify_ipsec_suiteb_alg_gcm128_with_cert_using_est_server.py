import pytest
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_11_verify_ipsec_suiteb_alg_gcm128_with_cert_using_est_server
]
class test_vxoa_11_verify_ipsec_suiteb_alg_gcm128_with_cert_using_est_server(system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA ID: VXOA-75851
    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.5.1
    Description: Verify that tunnels come up when using IPsec suiteb with gcm128 encryption.
    Test Steps:
            1. Configure an EST server and CAs to make sure the appliances get correct certificates from EST server.
            2. Open tunnel setting dialog and choose correct EEC for IPSec on test labels:
            3. Use Ipsec suiteb with gcm128 as encryption
            4. Verify IPSec tunnel is coming up.
            5. Verify traffic can be passed through these underlay tunnels.
    """
    def init(self):
        self.label = "autoTC11ee"+str(random.randint(1, 100))
        self.ports = 5050

    def test_vxoa_11_verify_ipsec_suiteb_alg_gcm128_with_cert_using_est_server(self):
        self.create_end_entity_profile(label=self.label, est_servers=[self.est_hostname])
        time.sleep(30)
        self.step.genStep("Verify End Entity Profile creation in audit log.")
        assert_true(self.verify_audit_log(label=self.label))
        time.sleep(60)
        for id in self.nepk_list:
            assert_true(self.verify_appiance_end_entity_cert(label=self.label, id=id))
        for sp in self.spsessions:
            assert_true(self.verify_appliance_log(profile=self.label, session=sp))
        self.step.genStep("Delete existing tunnels on the appliances")
        self.deleteTunnels(self.sps)
        self.add_ipsec_tunnel(self.sps, ipsec_suiteb="gcm128", ipsec_auth="null", ipsec_encrypt="aes128gcm16",
                              ike_auth="sha256", ike_encrypt="aes128", dhgroup="19", pfs_group="19", est=True,
                              certs=[self.label])
        self.step.genInfo("Verifying tunnels are up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)
        self.traffic.traffic_test(appliances=self.sps, client=self.client, server=self.server, client_ip=self.client_ip,
                                  server_ip=self.server_ip, tunnel_name="a2b", port=self.ports)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[11] TEARDOWN: Delete End-Entity profile {}".format(self.label))
            self.delete_end_entity_profile(label=self.label)
            self.deleteTunnels(self.sps)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)
