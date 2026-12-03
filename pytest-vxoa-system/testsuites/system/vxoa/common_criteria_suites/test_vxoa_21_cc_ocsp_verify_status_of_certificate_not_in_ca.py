import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ocsp,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_21_cc_ocsp_verify_status_of_certificate_not_in_ca
]
class test_vxoa_21_cc_ocsp_verify_status_of_certificate_not_in_ca(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74355
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- OCSP
    Supported version: 9.4.x
    Description: Verify that meaningful error is generated when the client requests
                 the status of a certificate that does not exist in the CA's database.
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. Create an end entity certificate in the end entity certificates for
        the appliance using the appliance tab.
        4. Remove the end entity certificate from the index.txt file.
        5. Start the OCSP responder on the TG.
        6. Check the status of the end entity certificate it should show as “unknown”
        7. Try to upload the end entity certificate signed by the Intermediate CA to the UI of the End Entity
            Certificates page.
        8. Check if OCSP client allows upload.
    Expected Result:
        Upload of the “unknown” status certificate should go through and it should perform OCSP operation.
    """
    def init(self):
        self.nw_label = "TC21_"+self.default_labels[0]
        self.nw_cn = "TC21_"+self.default_cn[0]

    def test_vxoa_21_cc_ocsp_verify_status_of_certificate_not_in_ca(self):
        # gms_cli_session = gmsCliHelper.createGmsCliSession(user="root", password=self.gms_pwd)
        self.step.genStep("Create new end-entity certificate in appliance {}".format(self.spsessions[0].hostname))
        self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label,
                                        common_name=self.nw_cn, san=self.san)
        time.sleep(60)
        self.sign_csr_and_upload(self.tg_ses[0], self.nw_label, appliance=self.spsessions[0].hostname, upload=False)
        assert_true(self.check_cert_status(self.tg_ses[0], cn_name=self.nw_cn), "Valid cert status verification failed "
                                                                                "for {}".format(self.nw_cn))
        self.step.genStep("Remove the end entity certificate from the index.txt file")
        self.copy_signed_certs(self.tg_ses[0], label=self.nw_label)
        self.tg_ses[0].execute("sed -i '/{}/d' /root/{}/intCA_dir/demoCA/"
                               "index.txt".format(self.nw_cn, self.ca_dir_names))
        self.restart_ocsp_responder(self.tg_ses[0])
        assert_true(self.check_cert_status_by_ocsp(self.wanemsession, cert_status="unknown", label=self.nw_label),
                    "Signed cert status is not {} in OCSP response".format("unknown"))
        self.step.genStep("Uploading unknown certificate")
        self.upload_signed_end_entity(self.tg_ses[0], nepk=self.nepk_list[0], label=self.nw_label)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[21] TEARDOWN: Delete and end-entity cert {}".format(self.nw_label))
            self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label, delete=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
