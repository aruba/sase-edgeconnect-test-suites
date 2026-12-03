import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_netflow,
    pytest.mark.test_077_mgmt_svcs_netflow_lan0_edit_vrf_neg
]
class TestMgmtSvcsNetflowLan0EditVrfNeg(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57628: Testcase to Verify Netflow and IPFIX with changing the VRF on the interface it was assigned.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_077_mgmt_svcs_netflow_lan0_edit_vrf_neg(self):
        # configure netflow collector
        # start netflow capture on collector
        # start traffic on TGs
        # verify netflow dump on tg
        self.updateMGMTServices(self.sp1['name'], netflowd=self.dep_interfaces[1])
        self.process_ipaddr = self.spb_lan0

        self.step.genStep('Verify with netflow collector at tg management ip')
        nfcollector_hostsess = self.tg_server['tgsess']
        nfcollector_ip = self.tg_server['mgmt_addr']
        self.configureNetflowCollector(self.sp1, nfcollector_ip)
        assert_false(self.verifyNetflowMgmtSvc(nfcollector_hostsess, verify_flow=False))

        self.step.genStep('Verify with netflow collector at tg-eth1')
        nfcollector_hostsess = createSpecificTgInfos([self.drive_data["local_tgs"][0]], 'full')[0]['tgsess']
        self.nfcollector_ip = self.local_tg1_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess))

        self.removeNetflowCollector(self.sp1)
        self.updateMGMTServices(self.sp1['name'], netflowd="any")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]], vrfs=["Default"],
                                           only_vrf_update=True)
        time.sleep(60)

        self.step.genStep('Verify with netflow collector at tg-eth1 again')
        self.updateMGMTServices(self.sp1['name'], netflowd=self.dep_interfaces[1])
        nfcollector_hostsess = createSpecificTgInfos([self.drive_data["local_tgs"][0]], 'full')[0]['tgsess']
        self.nfcollector_ip = self.local_tg1_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess, verify_flow=False))

        self.removeNetflowCollector(self.sp1)
        self.updateMGMTServices(self.sp1['name'], netflowd="any")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        time.sleep(60)

        self.step.genStep('Verify with netflow collector at tg-eth1 third time')
        self.updateMGMTServices(self.sp1['name'], netflowd=self.dep_interfaces[1])
        nfcollector_hostsess = createSpecificTgInfos([self.drive_data["local_tgs"][0]], 'full')[0]['tgsess']
        self.nfcollector_ip = self.local_tg1_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], netflowd="any")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.dep_interfaces[1]],
                                           vrfs=[self.dep_vrfs[1]], only_vrf_update=True)
        self.removeNetflowCollector(self.sp1)

