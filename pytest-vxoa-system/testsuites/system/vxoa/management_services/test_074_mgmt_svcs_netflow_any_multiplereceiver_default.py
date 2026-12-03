import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_netflow,
    pytest.mark.test_074_mgmt_svcs_netflow_any_multiplereceiver_default
]
class TestMgmtSvcsNetflowAnyMultipleReceiver(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57625: Testcase to Verify Netflow and IPFIX with multiple flow receivers using interfaces and labels in default and non-default VRFs.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']


    def test_074_mgmt_svcs_netflow_any_multiplereceiver_default(self):
        # configure netflow collector
        # start netflow capture on collector
        # start traffic on TGs
        # verify netflow dump on tg

        self.updateMGMTServices(self.sp1['name'], netflowd=self.dep_interfaces[2])
        self.process_ipaddr = self.spb_lan1
        self.step.genStep('Configure 2 netflow collectors')
        self.configureMultipleNetflowCollector(self.sp1, [self.local_tg2_dpip, self.remote_tg2_dpip])
        self.tx_action = self.expected_tx_action[0]
        self.nfcollector_ip = self.local_tg2_dpip
        assert_true(self.verifyNetflowMgmtSvc(self.tg_server['tgsess']))
        self.tx_action = self.expected_tx_action[2]
        self.nfcollector_ip = self.remote_tg2_dpip
        assert_true(self.verifyNetflowMgmtSvc(self.tg_client['tgsess']))


    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], netflowd="any")
        self.removeNetflowCollector(self.sp1)

