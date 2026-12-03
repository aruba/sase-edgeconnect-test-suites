import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *


pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ocsp,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_27_cc_ocsp_verify_when_responder_and_end_entity_signed_by_diff_ca
]
class test_vxoa_27_cc_ocsp_verify_when_responder_and_end_entity_signed_by_diff_ca(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74361
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- OCSP
    Supported version: 9.4.x
    Description: To verify OCSP responders in server's chain is not reachable
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. OCSP responder certificate signed by intCA
        4. generate and sign the End entity certificate with another CA(root CA)
        5. Upload the end entity certificate.
        7. Check if the UI allows upload of the certificate.
    Expected Result:
        Orchestrator should not allow the upload of the certificate when the end-entity is signed by different CA.
    """

    def init(self):
        self.nw_label = "TC27_" + self.default_labels[0]
        self.nw_cn = "TC27_" + self.default_cn[0]
        # self.conf_file = "tc27_validation.conf"

    def test_vxoa_27_cc_ocsp_verify_when_responder_and_end_entity_signed_by_diff_ca(self):
        self.step.genStep("Create new end-entity certificate in appliance {}".format(self.spsessions[0].hostname))
        self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label,
                                        common_name=self.nw_cn, san=self.san)
        time.sleep(60)
        self.step.genStep("Uploading end-entity cert when OCSP responder is unreachable should be allowed")
        try:
            self.sign_csr_and_upload(self.tg_ses[0], self.nw_label, appliance=self.spsessions[0].hostname, root_ca=True)
        except Exception as error:
            self.step.genInfo("{} \nUploading end-entity certificate signed by diff CA failed "
                              "as expected".format(error))

    def tearDown(self):
        try:
            self.step.genStep("Making OCSP responder up")
            self.restart_ocsp_responder(self.tg_ses[0])
            self.step.genInfo("TESTCASE[27] TEARDOWN: Delete and end-entity cert {}".format(self.nw_label))
            self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label, delete=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
