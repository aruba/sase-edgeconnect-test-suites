import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_10_cc_ipsec_tunnel_with_same_end_entity_diff_local_remote_ip
]
class test_vxoa_10_cc_ipsec_tunnel_with_same_end_entity_diff_local_remote_ip(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74344
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec Auth
    Supported version: 9.4.x
    Description: Verify the same certificate can be used By IPSec tunnels with
                different local and remote IP
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. Create an end entity certificate in the end entity certificates for
        the appliance using the appliance tab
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
        7. Repeat steps 4,5,6 in the remote appliance and the tunnel
        should come up using the end entity certificate on both sides
    Expected Result:
        Status of the tunnel should be up for local and remote appliance for the different local and remote IP with same
        end entity certificate.
    """
    def test_vxoa_10_cc_ipsec_tunnel_with_same_end_entity_diff_local_remote_ip(self):
        self.add_ipsec_tunnel(self.sps)
        self.step.genInfo("Verifying tunnels are up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)
        self.step.genStep("Create tunnels with different local and remote interface using same end-entity cert")
        self.wan_ips = []
        self.wan_ips.append(self.getIntfIP(sess=self.spsessions[0], intf="wan1", cli_type='spcli'))
        self.wan_ips.append(self.getIntfIP(sess=self.spsessions[1], intf="wan1", cli_type='spcli'))
        self.add_ipsec_tunnel(self.sps, alias=["tc10_ecva", "tc10_ecvb"])
        self.step.genStep("Verify the new tunnel is created on the appliances")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 2, loops=30)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[10] TEARDOWN: Delete tunnels configs on the appliances")
            self.deleteTunnels(self.sps)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)