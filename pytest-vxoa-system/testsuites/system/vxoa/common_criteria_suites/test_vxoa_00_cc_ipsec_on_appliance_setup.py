import pytest
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_00_cc_ipsec_on_appliance_setup
]
class TestVxoa00CCIpsecOnApplianceSetup(common_criteria_cert_temp, TestCase):
    """
    JIRA ID: VXOA-72664
    Common-criteria IPsec test setup
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec
    Supported version: 9.4.x
    Description: Test setup file for creating end-entity certs for appliances.
    Test Steps:
         Verify CC is enabled on the appliances & GMS, If CC is disabled, enable it.
         Following 2 steps are accomplished by enable_common_criteria.py from tools
             Setup Root & Intermediate CAs on the appliances
             Upload the root & intermediate certificates in custom CA trust store on GMS.
         Create CSRs for the appliances.
         Generate end-entity certificates for the appliances.
    """
    def test_vxoa_00_cc_ipsec_on_appliance_setup(self):
        self.step.genInfo("Verifying CC is enabled in GMS & appliances")
        if not self.check_cc_mode_gms():
            sys.exit("CC in GMS not enabled. Hence aborting the execution")
        self.enable_verify_orch_cert()
        for sp in self.spsessions:
            if not self.check_cc_mode_appliance(sp):
                sys.exit("Enabling CC on appliance {} failed. Hence aborting the execution".format(sp.hostname))
        time.sleep(60)
        for i, nepk in enumerate(self.nepk_list):
            self.generate_csr_for_appliance(nepk, label=self.default_labels[i], common_name=self.default_cn[i],
                                            san=self.san)
        time.sleep(60)
        for label, sp in zip(self.default_labels, self.spsessions):
            self.sign_csr_and_upload(self.tg_ses[0], label, appliance=sp.hostname)
