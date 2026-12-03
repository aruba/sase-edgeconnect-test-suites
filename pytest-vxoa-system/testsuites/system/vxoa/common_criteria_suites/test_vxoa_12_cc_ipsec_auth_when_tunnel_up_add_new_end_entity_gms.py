import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_12_cc_ipsec_auth_when_tunnel_up_add_new_end_entity_gms
]
class test_vxoa_12_cc_ipsec_auth_when_tunnel_up_add_new_end_entity_gms(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74346
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec Auth
    Supported version: 9.4.x
    Description: Renew/Add certificate when the tunnel is up and make sure the
                 tunnel stays up and use the new cert on next rekeying.- VIA GMS
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. Create an end entity certificate in the end entity certificates for
        the appliance using the appliance tab.
        4. From GMS under the tunnels tab->Underlay tunnels click Add Tunnel
        (fill General tab with the details of the tunnel being created the
        procedure is same as a normal IPsec tunnel) and then choose
        IKE tab.
        5. From the IKE tab under Peer authentication choose the End
        Entity certificate and select the certificate you want to use for
        the IPSec tunnel
        6. Make sure the CN (Common Name) used for the local and
        remote peer matches the common name used in the end entity
        certificate.
        7. Repeat steps 2,3,4 in the remote appliance and the tunnel should
        come up using the end entity certificate on both sides.
        8. Create a new end entity certificate for one of the appliances.
        9. Choose this new end entity certificate one that appliance for the
        IPSec tunnel that was already created for this appliance
        10. Check tunnel status

    Expected Result:
        Status of the tunnel should be up for local and remote appliance using the new end-entity cert.
    """
    def init(self):
        self.nw_label = "TC12_"+self.default_labels[0]
        self.nw_cn = "TC12_"+self.default_cn[0]


    def test_vxoa_12_cc_ipsec_auth_when_tunnel_up_add_new_end_entity_gms(self):
        self.step.genStep("Delete existing tunnels on the appliances")
        self.deleteTunnels(self.sps)
        self.add_ipsec_tunnel(self.sps, gms=True)
        self.step.genInfo("Verifying tunnels are up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)
        self.step.genStep("Create new end-entity certificate in appliance {}".format(self.spsessions[0].hostname))
        self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label,
                                        common_name=self.nw_cn, san=self.san)
        # self.generate_end_entity_for_appliance([self.spsessions[0]], [self.nw_label])
        time.sleep(60)
        self.sign_csr_and_upload(self.tg_ses[0], self.nw_label, appliance=self.spsessions[0].hostname)
        self.step.genStep("Change the tunnel config from GMS with the new end-entity certificate on both appliances")
        self.add_ipsec_tunnel(self.sps, ids=[self.nw_cn, self.default_cn[1]],
                              certs=[self.nw_label, self.default_labels[1]], gms=True)
        time.sleep(30)
        self.step.genInfo("Verifying tunnels are up with the new end-entity certs on appliance"
                          " {}".format(self.spsessions[0].hostname))
        for sp in self.spsessions:
            for check in range(21): self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=10)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[12] TEARDOWN: Delete tunnels configs on the appliances and "
                              "end-entity cert {}".format(self.nw_label))
            self.deleteTunnels(self.sps, gms=True)
            self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label, delete=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
