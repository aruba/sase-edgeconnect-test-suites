import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_mini_reg,
    pytest.mark.systemtest_vrf_mgmtsvcs_netflow,
    pytest.mark.test_072_mgmt_svcs_netflow_loopbacklabel_nondefault
]
class TestMgmtSvcsNetflowLoopbackLabelNonDefault(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-57623: Testcase to Verify Netflow and IPFIX with labeled loopback interface in non-default VRF.
    features: management services
    author: rbaranwal
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']

    def test_072_mgmt_svcs_netflow_loopbacklabel_nondefault(self):
        # configure netflow collector
        # start netflow capture on collector
        # start traffic on TGs
        # verify netflow dump on tg
        self.add_loopback(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip,
                          mask=self.loopbackmask, label=self.loopbacklabelname, vrf=self.dep_vrfs[1])
        loopback_network = re.search(r'\d+.\d+', self.loopbackip).group() + ".0.0/16"

        self.updateMGMTServices(self.sp1['name'], netflowd=self.loopbacklabelname)
        self.process_ipaddr = self.loopbackip

        self.step.genStep('Verify with netflow collector at tg management ip')
        nfcollector_hostsess = self.tg_server['tgsess']
        self.nfcollector_ip = self.tg_server['mgmt_addr']
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_false(self.verifyNetflowMgmtSvc(nfcollector_hostsess, verify_flow=False))

        self.step.genStep('Verify with netflow collector at tg-eth1')
        nfcollector_hostsess = createSpecificTgInfos([self.drive_data["local_tgs"][0]], 'full')[0]['tgsess']
        self.nfcollector_ip = self.local_tg1_dpip
        nfcollector_hostsess.execute("route add -net %s gw %s" % (loopback_network, self.spb_lan0))
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[0]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess))

        self.step.genStep('Verify with netflow collector at wanem')
        nfcollector_hostsess = createWanemCliSession()
        self.nfcollector_ip = self.wanem_datapath_ip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_false(self.verifyNetflowMgmtSvc(nfcollector_hostsess, verify_flow=False))

        self.step.genStep('Verify with netflow collector at remote tg-eth1')
        nfcollector_hostsess = createSpecificTgInfos([self.drive_data["remote_tgs"][0]], 'full')[0]['tgsess']
        self.nfcollector_ip = self.remote_tg1_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        self.tx_action = self.expected_tx_action[2]
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], netflowd="any")
        self.remove_loopback(sps=[self.sp1], interface=self.loopbackint)
        self.removeNetflowCollector(self.sp1)

