import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_netflow,
    pytest.mark.test_062_mgmt_svcs_netflow_mgmt0_default
]
class TestMgmtSvcsNetflowMgmt0Default(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57613: Testcase to Verify Netflow and IPFIX with mgmt0 in default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_062_mgmt_svcs_netflow_mgmt0_default(self):
        # configure netflow collector
        # start netflow capture on collector
        # start traffic on TGs
        # verify netflow dump on tg

        self.updateMGMTServices(self.sp1['name'], netflowd="mgmt0")
        self.process_ipaddr = self.sp1['mgmt_addr']

        self.step.genStep('Verify with netflow collector at tg management ip')
        nfcollector_hostsess = self.tg_server['tgsess']
        self.nfcollector_ip = self.tg_server['mgmt_addr']
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess, verify_flow=False))

        self.step.genStep('Verify with netflow collector at tg-eth1')
        nfcollector_hostsess = self.tg_server['tgsess']
        self.nfcollector_ip = self.local_tg2_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess))

        self.step.genStep('Verify with netflow collector at wanem')
        nfcollector_hostsess = createWanemCliSession()
        self.nfcollector_ip = self.wanem_datapath_ip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[1]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess))

        self.step.genStep('Verify with netflow collector at remote tg-eth1')
        nfcollector_hostsess = self.tg_client['tgsess']
        self.nfcollector_ip = self.tg_client['mgmt_addr']
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess, verify_flow=False))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], netflowd="any")
        self.removeNetflowCollector(self.sp1)

