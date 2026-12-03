import pytest
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_04_verify_tunnel_comes_up_when_using_sdwan_certificate
]
class test_vxoa_04_verify_tunnel_comes_up_when_using_sdwan_certificate(system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA ID:VXOA-75644
    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.5.1
    Description: Verify that tunnels come up when using SDWan Certificate option, and are able to pass traffic
                 Try adding the tunnels using the same label and there should be no issue
    Test Steps:
            1. Configure an EST server and CAs to make sure the appliances get correct certificates from EST server.
            2. Open tunnel setting dialog and choose correct EEC for IPSec on test labels:
            3. Apply an overlay to create underlay tunnels.
            4. Verify IPSec underlay tunnels are created by overlay.
            5. Verify traffic can be passed through these underlay tunnels.
    """
    def init(self):
        self.label = "autoTC04ee"+str(random.randint(1, 100))
        self.ports = 5050

    def test_vxoa_04_verify_tunnel_comes_up_when_using_sdwan_certificate(self):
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
        # self.step.genStep('Send traffic from %s to %s with iperf' % (self.tg_names[0], self.tg_names[2]))
        self.traffic.traffic_test(appliances=self.sps, client=self.client, server=self.server, client_ip=self.client_ip,
                                  server_ip=self.server_ip, tunnel_name="a2b", port=self.ports)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[04] TEARDOWN: Delete End-Entity profile {}".format(self.label))
            self.delete_end_entity_profile(label=self.label)
            self.deleteTunnels(self.sps)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)

