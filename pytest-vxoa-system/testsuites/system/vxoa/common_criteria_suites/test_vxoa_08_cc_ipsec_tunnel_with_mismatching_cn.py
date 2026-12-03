import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_08_cc_ipsec_tunnel_with_mismatching_cn
]
class test_vxoa_08_cc_ipsec_tunnel_with_mismatching_cn(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74343
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec Auth
    Supported version: 9.4.x
    Description: Verify the IPSec tunnel when the tunnel has mismatching CN in the
                 remote or local ID
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. From the tunnels tab, under Underlay tunnels click Add Tunnel
           (fill General tab with the details of the tunnel being created the procedure is same as a normal IPsec tunnel)
           and then choose IKE tab
        4. From the IKE tab under Peer authentication choose the End Entity certificate and select the certificate you
        want to use for the IPSec tunnel
        5. Make sure the CN(Common Name) used for the local and remote peer does not match the common name used in the
           remote peer
        6. Check the status of the tunnel
        7. Repeat the test by creating tunnels from GMS
    Expected Result:
        IPSec tunnel between the appliances should not come up
    """
    def init(self):
        self.nw_cn = ["test08_invalid_cn", self.default_cn[1]]

    def test_vxoa_08_cc_ipsec_tunnel_with_mismatching_cn(self):
        self.step.genStep("Creating IPSec tunnel with mismatching CN in appliances")
        self.add_ipsec_tunnel(self.sps, ids=self.nw_cn)
        self.step.genInfo("Verifying tunnels are not up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            for check in range(10): self.tun_cli.verifyTunnelsUpCount(sp, 0, loops=10)
        self.step.genStep("Creating IPsec tunnel from GMS with mismatching CN")
        self.add_ipsec_tunnel(self.sps, ids=self.nw_cn, gms=True)
        self.step.genInfo("Verifying tunnels are not up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            for check in range(10): self.tun_cli.verifyTunnelsUpCount(sp, 0, loops=10)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[08] TEARDOWN: Delete tunnels configs on the appliances")
            self.deleteTunnels(self.sps)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)