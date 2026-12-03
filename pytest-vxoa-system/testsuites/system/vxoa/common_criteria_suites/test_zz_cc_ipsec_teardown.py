import pytest
import time
import os
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *
import itertools

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_zz_cc_ipsec_teardown
]
class test_zz_cc_ipsec_teardown(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74363
    Common-criteria IPsec test setup
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec
    Supported version: 9.4.x
    Description: Test setup teardown
    Test Steps:
        Delete tunnels conf on the appliances.
        Delete CSRs of appliances from the orchestrator -using disable_common_criteria.py under tools.
        Delete the pem files created under /tmp in the nodes.

    """
    def test_zz_cc_ipsec_teardown(self):
        self.deleteTunnels(self.sps)
        for nepk, label in itertools.zip_longest(self.nepk_list, self.default_labels):
            self.generate_csr_for_appliance(nepk, label=label, delete=True)
        os.system('rm -rf /tmp/order_*')
        response = getGmsRestSession(GmsRestURL.ADD_CUSTOM_CA_CERT_STORE)
        for sp in self.spsessions:
            id = [ca['id'] for ca in response if sp.hostname in ca['alias']]
            if len(id) > 0:
                for val in id: deleteGmsRestSession(GmsRestURL.DEL_CUSTOM_CA_CERT_STORE % (str(val)))
                self.restart_gms_service()
