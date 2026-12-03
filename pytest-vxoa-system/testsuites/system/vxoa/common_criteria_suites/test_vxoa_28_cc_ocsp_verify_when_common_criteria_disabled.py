import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ocsp,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_28_cc_ocsp_verify_when_common_criteria_disabled
]
class test_vxoa_28_cc_ocsp_verify_when_common_criteria_disabled(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74362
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
        3. On the Orchestrator Advanced Properties – Set the cc.enable to false
        4. Try uploading the signed end-entity when cc mode off in GMS

    Expected Result:
        End-entity upload still works without OCSP validation.
    """
    def init(self):
        self.nw_label = "TC28_"+self.default_labels[0]
        self.nw_cn = "TC28_"+self.default_cn[0]

    def test_vxoa_28_cc_ocsp_verify_when_common_criteria_disabled(self):
        self.step.genStep("Create new end-entity certificate in appliance {}".format(self.spsessions[0].hostname))
        self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label,
                                        common_name=self.nw_cn, san=self.san)
        time.sleep(60)
        self.step.genStep("Disable CC mode in GMS")
        response = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
        response["cc.enable"] = False
        putGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES, response)
        self.restart_gms_service()
        time.sleep(60)
        self.sign_csr_and_upload(self.tg_ses[0], self.nw_label, appliance=self.spsessions[0].hostname)

    def tearDown(self):
        try:
            self.check_cc_mode_gms()
            self.step.genInfo("TESTCASE[28] TEARDOWN: Delete and end-entity cert {}".format(self.nw_label))
            self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label, delete=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
