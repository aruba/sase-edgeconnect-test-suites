import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.systemtest_vrf_mgmtsvcs_netflow,
    pytest.mark.test_65_mgmt_svcs_netflow_loopback_default_CFD_VXOA_56967
]
class TestMgmtSvcsNetflowLoopbackDefaultCFDVXOA56967(SystemVrfMgmtSvcsTemp, TestCase):
    """
    VXOA-61640: Testcase to Verify Netflow and IPFIX with loopback interface in default VRF
            and also to check the flows hitting BIO map1 and configured policy ACL
            CFD: TE-785: VXOA-56967
    author: Anil Rao
    """

    def init(self):
        self.tg_server = createSpecificTgInfos([self.drive_data["local_tgs"][1]], 'full')[0]
        self.tg_client = createSpecificTgInfos([self.drive_data["remote_tgs"][1]], 'full')[0]
        self.port = self.drive_data['port']
        self.udp_ports = ['2055']
        self.map_name = 'map1'
        self.priority_map = '20001 (ACL: 1000)'
        self.protocol = "udp"

    def test_65_mgmt_svcs_netflow_loopback_default_CFD_VXOA_56967(self):
        # configure netflow collector
        # start netflow capture on collector
        # start traffic on TGs
        # verify netflow dump on tg
        self.add_loopback(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip, mask=self.loopbackmask)
        loopback_network = re.search(r'\d+.\d+', self.loopbackip).group() + ".0.0/16"

        self.updateMGMTServices(self.sp1['name'], netflowd=self.loopbackint)
        self.process_ipaddr = self.loopbackip

        expected_flow_details_sp1 = [
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Map Name',
                 'value': self.map_name
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Priority in Map (ACL)',
                 'value': self.priority_map
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Overlay',
                 'value': self.BIO1
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Protocol',
                 'value': self.protocol
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Application',
                 'value': 'Netflow (port-protocol)'
                 }]

        self.step.genStep('Verify with netflow collector at tg management ip')
        nfcollector_hostsess = self.tg_server['tgsess']
        self.nfcollector_ip = self.tg_server['mgmt_addr']
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess, verify_flow=False))
        assert_true(self.verifyFlowDetail(src_ip=self.loopbackip, dst_ip=self.nfcollector_ip, sp=self.sp1, port=self.udp_ports[0],
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))

        self.step.genStep('Verify with netflow collector at tg-eth1')
        nfcollector_hostsess = self.tg_server['tgsess']
        self.nfcollector_ip = self.local_tg2_dpip
        nfcollector_hostsess.execute("route add -net %s gw %s" % (loopback_network, self.spb_lan0))
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess, verify_flow=False))
        assert_true(self.verifyFlowDetail(src_ip=self.loopbackip, dst_ip=self.nfcollector_ip, sp=self.sp1, port=self.udp_ports[0],
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))

        self.step.genStep('Verify with netflow collector at wanem')
        nfcollector_hostsess = createWanemCliSession()
        self.nfcollector_ip = self.wanem_datapath_ip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess, verify_flow=False))
        assert_true(self.verifyFlowDetail(src_ip=self.loopbackip, dst_ip=self.nfcollector_ip, sp=self.sp1, port=self.udp_ports[0],
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))

        self.step.genStep('Verify with netflow collector at remote tg-eth1')
        nfcollector_hostsess = self.tg_client['tgsess']
        self.nfcollector_ip = self.remote_tg2_dpip
        self.configureNetflowCollector(self.sp1, self.nfcollector_ip)
        assert_true(self.verifyNetflowMgmtSvc(nfcollector_hostsess, verify_flow=False))
        assert_true(self.verifyFlowDetail(src_ip=self.loopbackip, dst_ip=self.nfcollector_ip, sp=self.sp1, port=self.udp_ports[0],
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.updateMGMTServices(self.sp1['name'], netflowd="any")
        self.remove_loopback(sps=[self.sp1], interface=self.loopbackint)
        self.removeNetflowCollector(self.sp1)

