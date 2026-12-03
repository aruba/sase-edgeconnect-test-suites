import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ocsp,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_19_cc_ocsp_verify_client_connections_by_performing_ocsp_operations
]
class test_vxoa_19_cc_ocsp_verify_client_connections_by_performing_ocsp_operations(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74353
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
        4. Upload the signed end-entity cert for the appliance.
        5. Perform OCSP operations from the GMS.
    Expected Result:
        TG should be reachable from GMS and be able to perform the OCSP operations.
    """
    def init(self):
        self.nw_label = "TC19_"+self.default_labels[0]
        self.nw_cn = "TC19_"+self.default_cn[0]

    def test_vxoa_19_cc_ocsp_verify_client_connections_by_performing_ocsp_operations(self):
        gms_cli_session = gmsCliHelper.createGmsCliSession(user="root", password=self.gms_pwd)
        self.step.genStep("Create new end-entity certificate in appliance {}".format(self.spsessions[0].hostname))
        self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label,
                                        common_name=self.nw_cn, san=self.san)
        time.sleep(60)
        self.sign_csr_and_upload(self.tg_ses[0], self.nw_label, appliance=self.spsessions[0].hostname)
        assert_true(self.check_cert_status(self.tg_ses[0], cn_name=self.nw_cn), "Valid cert status verification failed "
                                                                                "for {}".format(self.nw_cn))
        self.copy_signed_certs(self.tg_ses[0], label=self.nw_label)
        self.step.genStep("Perform OCSP operation for the signed end-entity cert from the GMS")
        assert_true(self.check_cert_status_by_ocsp(self.wanemsession, cert_status="good", label=self.nw_label),
                    "Signed cert status is not {} in OCSP response".format("good"))

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[19] TEARDOWN: Delete and end-entity cert {}".format(self.nw_label))
            self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label, delete=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
