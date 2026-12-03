import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_loopback import *
from templates.vxoa.system_vxoa_dscp_per_interface_temp import *

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_11_Validate_Introducing_Loss_Latency
]
class TestFastMTUDiscoveryValidateIntroducingLossLatency(SystemVxoaFastMTUDiscoveryTemp, FlowsHelpers, TestCase):
    """
    VXOA-63804: Validate IPSEC UDP Tunnels Fast MTUD & Auto MTUD on introduceing Loss & Latency for
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.Set Tunnel Type as IPSec UDP for Labels MPLS1 & INET1
    2.Set Wanem ETH1 & ETH2 MTU as 1500
    3.Create Overlay with 'MPLS1' Label as Primary & Apply Overlay & Verify Tunnels are up
    4.Verify Fast MTUD in Audit Logs
    5.Verify Underlay Tunnel MTU is 1488
    6.Introduce latency 500s on ETH1 & ETH2 on WANEM
    7.Flap Sp tunnel interface
    8.Verify Fast MTUD in Audit Logs
    9.Verify Underlay Tunnel MTU is 1488
    10.Revert back the latency to 0ms
    11.Introduce loss 10% on ETH1 & ETH2 on WANEM
    12.Flap Sp tunnel interface
    13.Verify Fast MTUD in Audit Logs
    14.Verify Underlay Tunnel MTU is 1488
    15.Revert back the loss to 0%
    16.Set Wanem ETH1 & ETH2 MTU as 1400 & 1400
    17.Introduce latency 500s on ETH1 & ETH2 on WANEM
    18.Flap Sp tunnel interface
    19.Verify Auto MTUD in Audit Logs
    20.Verify Underlay Tunnel MTU is 1392 & 1392
    21.Revert back the latency to 0ms
    22.Set Wanem ETH1 & ETH2 MTU as 1400 & 1400
    23.Introduce loss 10% on ETH1 & ETH2 on WANEM
    24.Flap Sp tunnel interface
    25.Verify Auto MTUD in Audit Logs
    26.Verify Underlay Tunnel MTU is 1392 & 1392
    27.Revert back the loss to 0%
    """
    def init(self):
        pass


    def test_vxoa_FastMTUDiscovery_Validate_Introducing_Loss_Latency(self):

        self.step.genStep("#################### FAST MTU TESTING ###################")
        self.step.genStep("######### SETTING TUNNEL TYPE AS IPSEC UDP ######################")
        self.setTunnelTypeforLables(labels_list=['MPLS1', 'INET1'], tunnel_type='ipsec_udp')

        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session)

        self.step.genStep("################### SETTING WANEM ETH1 & ETH3 DELAY 0ms & LOSS 0% ###################")
        self.createDelayLoss(session=self.wanem_session, enable_loss=True, loss="0", interfaces=['eth1', 'eth3'])
        self.createDelayLoss(session=self.wanem_session, enable_delay=True, delay="0", interfaces=['eth1', 'eth3'])

        self.step.genStep("################### SETTING WANEM ETH1 DELAY 0 ms & LOSS 0% ###################")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_type='tg', dst_type='tg',
                            src_ip=self.tg_src_ip, dst_ip=self.tg_dst_ip, ping=False, tcp_ports='1000',
                            tcp_traffic_duration=10000)

        self.step.genStep("################### CREATE AND APPLY BIO - 2 UNDERLAY TUNNEL #############################")
        self.createBIO()
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

        self.step.genStep(
            "################### VERIFY FAST MTU DISCOVERY SUCCEEDED MSG IN AUDIT LOG #############################")

        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"Auto FASTMTU discovery succeeded\"", validate=True)

        self.step.genStep("################### VERIFY MTU is 1488 #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1488)

        expected_flow_details1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': self.ol_tunnel_name[0]
             }
        ]

        self.verifyFlowDetail(src_ip=self.tg_src_ip, dst_ip=self.tg_dst_ip, port=self.port,
                              sp=self.sps[0], multiple_details=True, expected_flow_details=expected_flow_details1,
                              loops=5)

        self.step.genStep("################### Creating LATENCY of 500ms on ETH1 & ETH3 ###################")
        self.createDelayLoss(session=self.wanem_session, enable_delay=True, delay="500", interfaces=['eth1', 'eth3'])

        self.step.genStep("#################### FLAP SP INTERFACE ###################")
        self.flap_sp_interface(self.spsessions[0], 'wan0')

        self.step.genStep(
            "################### VERIFY FAST MTU DISCOVERY SUCCEEDED MSG IN AUDIT LOG #############################")
        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"Auto FASTMTU discovery succeeded\"", validate=True)

        self.step.genStep("################### VERIFY MTU is 1488 #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1488)

        self.step.genStep("################## SETTING LATENCY BACK TO 0ms on ETH1 & ETH3 ###################")
        self.createDelayLoss(session=self.wanem_session, enable_delay=True, delay="0", interfaces=self.wanem_interfaces)

        self.step.genStep("################### Creating LOSS of 10% on ETH1 & ETH2 ###################")
        self.createDelayLoss(session=self.wanem_session, enable_loss=True, loss="10", interfaces=self.wanem_interfaces)

        self.step.genStep("#################### FLAP SP INTERFACE ###################")
        self.flap_sp_interface(self.spsessions[0], 'wan0')

        self.step.genStep(
            "################### VERIFY FAST MTU DISCOVERY SUCCEEDED MSG IN AUDIT LOG #############################")
        self.verifyMTUDInAuditLogs(peer1_session=self.spsessions[0], peer2_session=self.spsessions[1],
                                   pattern="\"Auto FASTMTU discovery succeeded\"", validate=True)

        self.step.genStep("################### VERIFY MTU is 1488 #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1488)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1488)

        self.step.genStep("################### SETTING LOSS BACK TO 0% on ETH1 & ETH3 ###################")
        self.createDelayLoss(session=self.wanem_session, enable_loss=True, loss="0", interfaces=self.wanem_interfaces)

        self.step.genStep("############# AUTO MTU TESTING #########################")

        self.step.genStep("################### SETTING WANEM EGRESS MTU  ###################")
        self.modWanemMtu(self.wanem_session,mtu_list=[1400, 1500, 1400])

        self.step.genStep("################### Creating LATENCY of 500ms on ETH1 & ETH2 ###################")
        self.createDelayLoss(session=self.wanem_session, enable_delay=True, delay="500", interfaces=self.wanem_interfaces)

        self.step.genStep("#################### FLAP SP INTERFACE ###################")
        self.flap_sp_interface(self.spsessions[0], 'wan0')

        time.sleep(60)

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1392)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1392)

        self.step.genStep("################ SETTING LATENCY BACK to 0ms ###############")
        self.createDelayLoss(session=self.wanem_session, enable_delay=True, delay="0", interfaces=self.wanem_interfaces)

        ############# AUTO MTU #########################

        self.step.genStep("################### SETTING WANEM EGRESS MTU ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1200, 1500, 1200])

        self.step.genStep("################### Creating LOSS of 10% on ETH1 & ETH3 ###################")
        self.createDelayLoss(session=self.wanem_session, enable_loss=True, loss="10", interfaces=self.wanem_interfaces)

        self.step.genStep("#################### FLAP SP INTERFACE ###################")
        self.flap_sp_interface(self.spsessions[0], 'wan0')

        time.sleep(60)

        self.step.genStep("################### VERIFY MTU #############################")
        self.verifyTunnelMTU(self.spsessions[0], self.ul_tunnel_name[0], 1200)
        self.verifyTunnelMTU(self.spsessions[1], self.ul_tunnel_name[1], 1200)

        self.step.genStep("################ SETTING LOSS BACK to 0% on ETH1 & ETH3 ###############")
        self.createDelayLoss(session=self.wanem_session, enable_loss=True, loss="0", interfaces=self.wanem_interfaces)
        self.abortSpTraffic(src=self.sps[0], only_source=True)


    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.step.genStep("################### SETTING WANEM EGRESS MTU -1500 ###################")
        self.modWanemMtu(self.wanem_session, mtu_list=[1500, 1500, 1500], interface_list=self.wanem_interfaces)
        self.removeBIO()
        self.createDelayLoss(session=self.wanem_session, enable_loss=True, loss="0", interfaces=self.wanem_interfaces)
        self.createDelayLoss(session=self.wanem_session, enable_delay=True, delay="0", interfaces=self.wanem_interfaces)