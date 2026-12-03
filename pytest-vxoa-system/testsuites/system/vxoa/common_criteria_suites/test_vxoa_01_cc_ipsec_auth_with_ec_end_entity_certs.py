import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_01_cc_ipsec_auth_with_ec_end_entity_certs
]
class test_vxoa_01_cc_ipsec_auth_with_ec_end_entity_certs(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74336
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec Auth
    Supported version: 9.4.x
    Description: Verify the IPSec tunnels between the appliances comes up using the
                 end entity certificates of the appliances.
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
        Status of the tunnel should be up for local and remote appliance.
    """
    def test_vxoa_01_cc_ipsec_auth_with_ec_end_entity_certs(self):
        self.add_ipsec_tunnel(self.sps)
        self.step.genInfo("Verifying tunnels are up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[01] TEARDOWN: Delete tunnels configs on the appliances")
            self.deleteTunnels(self.sps)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)