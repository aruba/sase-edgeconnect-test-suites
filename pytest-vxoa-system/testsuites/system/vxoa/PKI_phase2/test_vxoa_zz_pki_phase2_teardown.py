import pytest
import time
import os
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_pki_phase2_temp import *
import itertools

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_zz_pki_phase2_teardown
]
class test_vxoa_zz_pki_phase2_teardown(system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA_ID:VXOA-75651

    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.4.x
    Description: Test setup teardown
    Test Steps:
        Delete EST server
        Delete tunnels conf on the appliances.
        Delete CSRs of appliances from the orchestrator -using disable_common_criteria.py under tools.
        Delete the pem files created under /tmp in the nodes.

    """
    def test_vxoa_zz_pki_phase2_teardown(self):
        self.create_est_server(delete=True)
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
