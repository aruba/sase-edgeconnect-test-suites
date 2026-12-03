import pytest
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import random

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_05_verify_tunnel_comes_up_when_using_same_label_as_end_entity_profile
]
class test_vxoa_05_verify_tunnel_comes_up_when_using_same_label_as_end_entity_profile\
            (system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA ID:VXOA-75645
    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.5.1
    Description: Try adding the tunnels using the same label and there should be no issue.
    Test Steps:
        1. Make sure appliances in testbed get EE certs.
        2. Create IPSec tunnels using this label of the EE cert.
        3. Create another pair tunnels using the same label.
        4. Verify these tunnels can be created and work well.
    """
    def init(self):
        self.label = "autoTC05ee"+str(random.randint(2, 100))

    def test_vxoa_05_verify_tunnel_comes_up_when_using_same_label_as_end_entity_profile(self):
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
        self.traffic.traffic_test(appliances=self.sps, client=self.client, server=self.server, client_ip=self.client_ip,
                                  server_ip=self.server_ip, tunnel_name="a2b", port=8004)
        self.step.genStep("Create another IPsec tunnel using the same label {}".format(self.label))
        self.wan_ips = [self.sp0_wan1_ip, self.sp1_wan1_ip]
        """
        self.iperf.ping_test(self.client, "<redacted-ip>")
        self.iperf.ping_test(self.client, "<redacted-ip>", pkt_size="1500")
        self.iperf.ping_test(self.client, "<redacted-ip>", pkt_size="3000")
        self.iperf.ping_test(self.client, "<redacted-ip>", pmtu=True)
        self.iperf.getFlowDetailRest(self.sps[0], src_ip="<redacted-ip>", dst_ip="<redacted-ip>")
        self.iperf.start_traffic(self.server, self.client, port=6001, server_bind="<redacted-ip>", client_bind="<redacted-ip>",
                                 server_ip="<redacted-ip>", duration=60)
        self.iperf.stop_traffic(self.server, self.client, port=6001)
        """
        self.add_ipsec_tunnel(self.sps, certs=[self.label], alias=["a2bnew", "b2anew"], est=True)
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 2, loops=30)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[05] TEARDOWN: Delete End-Entity profile {}".format(self.label))
            self.delete_end_entity_profile(label=self.label)
            self.deleteTunnels(self.sps)
        except Exception as error:
            self.step.genWarning("Exception: %s" % error)

