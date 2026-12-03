import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_05_cc_ipsec_auth_with_diff_signing_alg_in_end_entity_certs
]
class test_vxoa_05_cc_ipsec_auth_with_diff_signing_alg_in_end_entity_certs(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74340
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec Auth
    Supported version: 9.4.x
    Description: Verify the IPSec tunnels between the appliances with different
                signing algorithms in end entity certs
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. Create an end entity certificate in the end entity certificates for the appliance using the appliance tab
        4. Try the test with different signing algorithms for end entity certificate
        5. From the tunnels tab, under Underlay tunnels click Add Tunnel (fill General tab with the details of
            the tunnel being created the procedure is same as a normal IPsec tunnel) and then choose IKE tab
        6. From the IKE tab under Peer authentication choose the End Entity certificate and select the certificate you
            want to use for the IPSec tunnel
        7. Make sure the CN (Common Name) used for the local and remote peer matches the common name used in the
            end entity certificate
        8. Repeat steps 3,4,5 on the remote appliance and the tunnel should come up using the end entity certificate
            on both sides

    Expected Result:
        Status of the tunnel should be up for local and remote appliance using the new end-entity cert.
    """
    def init(self):
        self.nw_label = ["TC05_"+self.default_labels[0], "TC05_"+self.default_labels[1]]
        self.nw_cn = ["TC05_"+self.default_cn[0], "TC05_"+self.default_cn[1]]
        self.signing_alg = ["ecdsa_secp521r1_with_sha512", "rsa_3072_with_sha384"]


    def test_vxoa_05_cc_ipsec_auth_with_diff_signing_alg_in_end_entity_certs(self):
        self.step.genStep("Delete if existing tunnels on the appliances")
        self.deleteTunnels(self.sps)
        self.step.genStep("Create new end-entity certificate in appliance {}".format(self.spsessions[0].hostname))
        for i, nepk in enumerate(self.nepk_list):
            self.step.genStep("Create new end-entity certificate in appliance {} with signing algorithm "
                              "{}".format(self.spsessions[i].hostname, self.signing_alg[i]))
            self.generate_csr_for_appliance(nepk, label=self.nw_label[i], common_name=self.nw_cn[i],
                                            san=self.san, algorithm=self.signing_alg[i])
        time.sleep(60)
        for label, sp in zip(self.nw_label, self.spsessions):
            self.sign_csr_and_upload(self.tg_ses[0], label, appliance=sp.hostname)
        self.step.genStep("Configure tunnels on appliances with the end-entity certs having different "
                          "signing algorithms")
        self.add_ipsec_tunnel(self.sps, ids=self.nw_cn, certs=self.nw_label)
        time.sleep(30)
        self.step.genInfo("Verifying tunnels are up with different signing algorithms on"
                          " end-entity certs of appliances")
        for sp in self.spsessions:
            for check in range(21): self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=10)
        self.deleteTunnels(self.sps)
        self.step.genStep("Configure tunnels from GMS")
        self.add_ipsec_tunnel(self.sps, ids=self.nw_cn, certs=self.nw_label, gms=True)
        self.step.genInfo("Verifying tunnels(created from GMS) are up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[05] TEARDOWN: Delete tunnels configs on the appliances and "
                              "end-entity cert {}".format(self.nw_label))
            self.deleteTunnels(self.sps)
            for i, nepk in enumerate(self.nepk_list):
                self.generate_csr_for_appliance(self.nepk_list[i], label=self.nw_label[i], delete=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
