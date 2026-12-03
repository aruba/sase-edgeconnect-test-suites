import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_04_cc_ipsec_auth_with_diff_encryption_alg_in_ike_and_ipsec
]
class test_vxoa_04_cc_ipsec_auth_with_diff_encryption_alg_in_ike_and_ipsec(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74339
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec Auth
    Supported version: 9.4.x
    Description: Verify the IPSec tunnels between the appliances with different
                encryption algorithms in the IKE and IPSec tabs
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. Create an end entity certificate in the end entity certificates with
        an authentication algorithm for the appliance using the appliance
        tab
        4. From the tunnels tab, under Underlay tunnels click Add Tunnel
        (fill General tab with the details of the tunnel being created the
        procedure is same as a normal IPsec tunnel) and then choose
        IKE tab
        5. From the IKE tab under Peer authentication choose the End
        Entity certificate and select the certificate you want to use for
        the IPSec tunnel
        6. Make sure the CN(Common Name) used for the local and
        remote peer matches the common name used in the end entity
        certificate
        7. From the IKE tab under Encryption Algorithm choose an
        authentication algorithm to be used for the test
        8. From the IPSec tab under Encryption Algorithm choose an
        authentication algorithm to be used for the test
        9. Repeat steps 4,5,6,7,8 on the remote appliance and the tunnel
        should come up using the end entity certificate on both sides
        10. Check the status of the tunnels
        11. Repeat the test- by creating tunnels from GMS.
    Expected Result:
        Status of the tunnel should be up for local and remote appliance.
    """
    def test_vxoa_04_cc_ipsec_auth_with_diff_encryption_alg_in_ike_and_ipsec(self):
        self.step.genStep("Delete if any existing tunnels on the appliances")
        self.deleteTunnels(self.sps)
        self.step.genStep("Configure tunnels using end-entity certificates with different encryption algorithms in"
                          " ike and Ipsec")
        self.add_ipsec_tunnel(self.sps, ike_auth="null", ike_encrypt="aes256gcm16", ike_prf="prfsha384",
                              ipsec_encrypt="aes128gcm16", ipsec_auth="null")
        time.sleep(20)
        self.step.genInfo("Verifying tunnels are up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)
        self.deleteTunnels(self.sps)
        self.step.genStep("Configure tunnels from GMS")
        self.add_ipsec_tunnel(self.sps, ike_auth="null", ike_encrypt="aes256gcm16", ike_prf="prfsha384",
                              ipsec_encrypt="aes128gcm16", ipsec_auth="null", gms=True)
        self.step.genInfo("Verifying tunnels(created from GMS) are up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[04] TEARDOWN: Delete tunnels configs on the appliances")
            self.deleteTunnels(self.sps)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)