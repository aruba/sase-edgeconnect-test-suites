import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ocsp,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_20_cc_ocsp_verify_when_end_entity_cert_revoked
]
class test_vxoa_20_cc_ocsp_verify_when_end_entity_cert_revoked(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74354
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- OCSP
    Supported version: 9.4.x
    Description: Verify that correct error is generated when end entity certificate in
                 the server's chain is revoked
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. Create an end entity certificate in the end entity certificates for
        the appliance using the appliance tab.
        4. Revoke the end entity certificate in the chain.
        5. restart the OCSP responder on the TG.
        6. Check the status of the end entity certificate to make sure it is revoked.
        7. Try to upload the end entity certificate signed by the
        Intermediate CA to the UI of the End Entity Certificates page.
        8. Check if OCSP client allows upload.
    Expected Result:
        Upload should not be allowed. Revoked certificate in the chain should show the message below in server.log
         when an end entity certificate is uploaded
    """
    def init(self):
        self.nw_label = "TC20_"+self.default_labels[0]
        self.nw_cn = "TC20_"+self.default_cn[0]

    def test_vxoa_20_cc_ocsp_verify_when_end_entity_cert_revoked(self):
        self.step.genStep("Create new end-entity certificate in appliance {}".format(self.spsessions[0].hostname))
        self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label,
                                        common_name=self.nw_cn, san=self.san)
        time.sleep(60)
        self.sign_csr_and_upload(self.tg_ses[0], self.nw_label, appliance=self.spsessions[0].hostname, upload=False)
        assert_true(self.check_cert_status(self.tg_ses[0], cn_name=self.nw_cn), "Valid cert status verification failed "
                                                                                "for {}".format(self.nw_cn))
        assert_true(self.revoke_certificate(self.tg_ses[0], label=self.nw_label))
        self.step.genInfo("Verify certificate status is revoked")
        assert_false(self.check_cert_status(self.tg_ses[0], cn_name=self.nw_cn), "Valid cert status verification failed "
                                                                                "for {}".format(self.nw_cn))
        self.restart_ocsp_responder(self.tg_ses[0])
        try:
            self.upload_signed_end_entity(self.tg_ses[0], nepk=self.nepk_list[0], label=self.nw_label)
        except Exception as error:
            self.step.genInfo("{} \nUploading revoked end-entity certificate failed as expected".format(error))

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[20] TEARDOWN: Delete and end-entity cert {}".format(self.nw_label))
            self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label, delete=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
