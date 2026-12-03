import pytest
import time
import sys
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.pki_phase2,
    pytest.mark.test_vxoa_00_pki_phase2_setup
]
class TestVxoa00PKIphase2Setup(system_vxoa_pki_phase2_temp, TestCase):
    """
    JIRA ID: VXOA-75640
    author: sselvarajan
    Category/group:
    Feature:PKI phase2
    Supported version: 9.5.1
    Description: Test setup file for PKI phase2
    Test Steps:
        1.Enable custom trust store on the orchestrator.
        2.Add the EST server hostname in the appliances.
        3.Create new CA on the EST server.
        4.Start the EST server.
        5.Create the EST server profile on the orchestrator.
    """
    def init(self):
        pass

    def test_vxoa_00_pki_phase2_setup(self):
        self.enable_disable_custom_ca_trust_store()
        self.add_hosts_in_appliances()
        self.create_est_ca_cert(session=self.est_server)
        self.run_est_server()
        self.create_est_server()




