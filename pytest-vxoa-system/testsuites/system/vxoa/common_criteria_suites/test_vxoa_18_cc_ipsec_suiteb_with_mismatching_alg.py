import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_18_cc_ipsec_suiteb_with_mismatching_alg
]
class test_vxoa_18_cc_ipsec_suiteb_with_mismatching_alg(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74352
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec-SuiteB Auth
    Supported version: 9.4.x
    Description: Negative testcases
        IPSec tunnels should not come up when IPSec Suite B preset on one side is GCM-128 and other side is GCM-256
        IPSec tunnels should not come up when IPSec Suite B preset on one side is GMAC-128 and other side is GMAC-256
        IPSec tunnels should not come up when IPSec Suite B preset on one side is GCM-128 and other side is GMAC-128
        IPSec tunnels should not come up when IPSec Suite B preset on one side is GCM-256 and other side is GMAC-256
        IPSec tunnels should not come up when IPSec Suite B preset on one side is GCM-128 and other side is GMAC-256
        IPSec tunnels should not come up when IPSec Suite B preset on one side is GCM-256 and other side is GMAC-128
        IPSec tunnel should not come up when the DH groups mismatch-try combinations of different DH groups on
            both sides
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. Create an end entity certificate in the end entity certificates for the appliance using the appliance tab
        4. From the tunnels tab, under Underlay tunnels click Add Tunnel (fill General tab with the details of the
        tunnel being created the procedure is same as a normal IPsec tunnel)
        5. Create an IPSEC tunnel on the appliance using the end entity certificate (details to create in IPSEC tunnel
         tests)
        6.Perform the negative testcases as per description.
        7. Check the status of the tunnel
    Expected Result:
        Status of the tunnel should be up for local and remote appliance.
    """
    def init(self):
        self.new_labels = self.default_labels.copy()[::-1]

    def test_vxoa_18_cc_ipsec_suiteb_with_mismatching_alg(self):
        self.step.genStep("Delete existing tunnels on the appliances")
        self.deleteTunnels(self.sps)
        self.step.genStep("TC18(1): Configure IPsec tunnels with IPSec Suite B preset on one side is GCM-128 and "
                          "other side is GCM-256")
        self.add_ipsec_tunnel([self.sps[0]], ipsec_suiteb="gcm128", ipsec_auth="null", ipsec_encrypt="aes128gcm16",
                              ike_auth="sha256", ike_encrypt="aes128", dhgroup="19", pfs_group="19")
        self.add_ipsec_tunnel([self.sps[1]], certs=self.new_labels,
                              ipsec_suiteb="gcm256", ipsec_auth="null", ipsec_encrypt="aes256gcm16", ike_auth="sha384",
                              ike_encrypt="aes256", dhgroup="20", pfs_group="20")
        self.step.genInfo("TC18(1):Verifying tunnels are not up with mismatching Ipsec-suiteb algorithms")
        self.verify_tunnels()
        self.step.genStep("TC18(2): Configure IPsec tunnels with IPSec Suite B preset on one side is GCM-128 and "
                          "other side is GCM-256")
        self.add_ipsec_tunnel([self.sps[0]], ipsec_suiteb="gmac128", ipsec_auth="aes128gmac", ipsec_encrypt="null",
                              ike_auth="sha256", ike_encrypt="aes128", dhgroup="19", pfs_group="19")
        self.add_ipsec_tunnel([self.sps[1]], certs=self.new_labels,
                              ipsec_suiteb="gmac256", ipsec_auth="aes256gmac", ipsec_encrypt="null",
                              ike_auth="sha384", ike_encrypt="aes256", dhgroup="20", pfs_group="20")
        self.step.genInfo("TC18(2):Verifying tunnels are not up with mismatching Ipsec-suiteb algorithms")
        self.verify_tunnels()
        self.step.genStep("TC18(3): Configure IPsec tunnels with IPSec Suite B preset on one side is GCM-128 and "
                          "other side is GMAC-128")
        self.add_ipsec_tunnel([self.sps[0]], ipsec_suiteb="gcm128", ipsec_auth="null", ipsec_encrypt="aes128gcm16",
                              ike_auth="sha256", ike_encrypt="aes128", dhgroup="19", pfs_group="19")
        self.add_ipsec_tunnel([self.sps[1]], certs=self.new_labels, ipsec_suiteb="gmac128", ipsec_auth="aes128gmac",
                              ipsec_encrypt="null", ike_auth="sha256", ike_encrypt="aes128", dhgroup="19",
                              pfs_group="19")
        self.step.genInfo("TC18(3):Verifying tunnels are not up with mismatching Ipsec-suiteb algorithms")
        self.verify_tunnels()
        self.step.genStep("TC18(4): Configure IPsec tunnels with IPSec Suite B preset on one side is GCM-256 and "
                          "other side is GMAC-256")
        self.add_ipsec_tunnel([self.sps[0]],
                              ipsec_suiteb="gcm256", ipsec_auth="null", ipsec_encrypt="aes256gcm16", ike_auth="sha384",
                              ike_encrypt="aes256", dhgroup="20", pfs_group="20")
        self.add_ipsec_tunnel([self.sps[1]], certs=self.new_labels,
                              ipsec_suiteb="gmac256", ipsec_auth="aes256gmac", ipsec_encrypt="null",
                              ike_auth="sha384", ike_encrypt="aes256", dhgroup="20", pfs_group="20")
        self.step.genInfo("TC18(4):Verifying tunnels are not up with mismatching Ipsec-suiteb algorithms")
        self.verify_tunnels()
        self.step.genStep("TC18(5): Configure IPsec tunnels with IPSec Suite B preset on one side is GCM-128 and "
                          "other side is GMAC-256")
        self.add_ipsec_tunnel([self.sps[0]], ipsec_suiteb="gcm128", ipsec_auth="null", ipsec_encrypt="aes128gcm16",
                              ike_auth="sha256", ike_encrypt="aes128", dhgroup="19", pfs_group="19")
        self.add_ipsec_tunnel([self.sps[1]], certs=self.new_labels,
                              ipsec_suiteb="gmac256", ipsec_auth="aes256gmac", ipsec_encrypt="null",
                              ike_auth="sha384", ike_encrypt="aes256", dhgroup="20", pfs_group="20")
        self.step.genInfo("TC18(5):Verifying tunnels are not up with mismatching Ipsec-suiteb algorithms")
        self.verify_tunnels()
        self.step.genStep("TC18(6): Configure IPsec tunnels with IPSec Suite B preset on one side is GCM-256 and "
                          "other side is GMAC-128")
        self.add_ipsec_tunnel([self.sps[0]],
                              ipsec_suiteb="gcm256", ipsec_auth="null", ipsec_encrypt="aes256gcm16", ike_auth="sha384",
                              ike_encrypt="aes256", dhgroup="20", pfs_group="20")
        self.add_ipsec_tunnel([self.sps[1]], certs=self.new_labels, ipsec_suiteb="gmac128", ipsec_auth="aes128gmac",
                              ipsec_encrypt="null", ike_auth="sha256", ike_encrypt="aes128", dhgroup="19",
                              pfs_group="19")
        self.step.genInfo("TC18(6):Verifying tunnels are not up with mismatching Ipsec-suiteb algorithms")
        self.verify_tunnels()
        self.step.genStep("TC18(7): Configure IPsec tunnels with IPSec Suite B preset is None and different DH groups"
                          "appliances")
        self.add_ipsec_tunnel([self.sps[0]],
                              ipsec_suiteb="gcm256", ipsec_auth="null", ipsec_encrypt="aes256gcm16", ike_auth="sha384",
                              ike_encrypt="aes256", dhgroup="20", pfs_group="20")
        self.add_ipsec_tunnel([self.sps[0]], dhgroup="19")
        self.add_ipsec_tunnel([self.sps[1]], certs=self.new_labels, dhgroup="20")
        self.step.genInfo("TC18(7):Verifying tunnels are not up with mismatching DH-groups")
        self.verify_tunnels()

    def verify_tunnels(self):
        for sp in self.spsessions:
            for check in range(10): self.tun_cli.verifyTunnelsUpCount(sp, 0, loops=20)
        self.deleteTunnels(self.sps)


    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[18] TEARDOWN: Delete tunnels configs on the appliances")
            self.deleteTunnels(self.sps)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)