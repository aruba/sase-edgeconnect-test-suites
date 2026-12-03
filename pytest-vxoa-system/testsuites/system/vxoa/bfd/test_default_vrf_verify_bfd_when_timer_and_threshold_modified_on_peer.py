import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_bfd,
    pytest.mark.test_default_vrf_verify_bfd_when_timer_and_threshold_modified_on_peer
]
class TestDefaultVrfVerifyBfdWhenTimerAndThresholdModifiedOnPeer(SystemVxoaVrfBfdTemp, TestCase):
    """
    Verify BFD session when BFD timer and threshold values are modifed on peer node with traffic on.
    VXOA-XXXXX  
    author: lab_user
    """

    def init(self):
        self.rtr_id_sp = self.sp1_lo0_ip
        self.rtr_id_vr = self.vr_lbk_ips[0][0]
        self.ospf_area_sp = '0.0.0.0'
        self.ospf_area_vr = 0
        self.ospf_pr_id = 100
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_default_vrf_vr)
        self.default_vrf_vr_intf_to_sp1_nw = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.default_vrf_vr_intf_to_sp1_nw = self.default_vrf_vr_intf_to_sp1_nw.split("/")[0]
        self.ospf_wildcard_mask24 = '0.0.0.255'
        self.vr_ospf_config = {
            'process_id': self.ospf_pr_id,
            'router_id': self.rtr_id_vr,
            'redistribute': [],
            'networks': [
                [self.default_vrf_vr_intf_to_sp1_nw, self.ospf_wildcard_mask24, self.ospf_area_vr]
            ]
        }

        # Configure static routes on VRs to reach loopback ip of appliance
        self.step.genStep("Configure static routes on VRs to reach loopback ip (rtr id) of appliance")
        cmd_list1 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo0_ip, self.sp1_intf_to_default_vrf_vr_ip), 'end']
        cmd_list2 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo1_ip, self.sp1_intf_to_red_vrf_vr_ip), 'end']
        cmd_list3 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo2_ip, self.sp1_intf_to_blue_vrf_vr_ip), 'end']
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list1)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=cmd_list2)
        self.config_vr(self.vrs[2]['vr_sess'], cmd_list=cmd_list3)

        # Configure static route on appliance to reach loopback ip of VRs
        self.step.genStep("Configure static route on appliance to reach loopback ip of VRs")
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][0]+"/32",
                                 nhop=self.default_vrf_vr_intf_to_sp1_ip, vrf=self.default_vrf)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][1]+"/32",
                                 nhop=self.red_vrf_vr_intf_to_sp1_ip, vrf=self.red_vrf)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][2]+"/32",
                                 nhop=self.blue_vrf_vr_intf_to_sp1_ip, vrf=self.blue_vrf)

    def test_default_vrf_verify_bfd_when_timer_and_threshold_modified_on_peer(self):
        sp_rx_interval = 300
        sp_tx_interval = 300
        sp_detect_multiplier = 3
        for sp in self.sps:
            self.enable_bfd_globally(sp, segment=self.default_vrf, min_rx=sp_rx_interval, \
                                     min_tx=sp_tx_interval, multiplier=sp_detect_multiplier)

        self.step.genStep("Configure OSPF on appliance %s for segment %s" % (self.sp1['name'], self.default_vrf))
        self.enable_ospf_sp(self.sp1, segment=self.default_vrf, rtr_id=self.rtr_id_sp,
                            redist_map=self.default_ospf_rtmap)
        self.add_ospf_area_sp(self.sp1, segment=self.default_vrf, area=self.ospf_area_sp)
        self.config_ospf_intfs_sp(self.sp1, self.sp1_intf_to_default_vrf_vr, segment=self.default_vrf)

        self.step.genStep("Configure OSPF on VR %s" % self.sp1_default_vrf_vr)
        self.config_ospf_vr(self.vrs[0]['vr_sess'], config=self.vr_ospf_config)

        vr_tx_interval = 300
        vr_rx_interval = 300
        vr_detect_multiplier = 3
        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.default_vrf_vr_intf_to_sp1], ospf_pr=self.ospf_pr_id)

        time.sleep(30)
        self.step.genStep("Verify ospf neighbor state before timers change")
        assert_true(self.isOspfNeighborsStateFull(self.sp1, segment=self.default_vrf, neighbors=[self.rtr_id_vr]))

        self.step.genStep(
            "Wait for 30 more seconds so that bfd session uptime increases and helps in later for comparison")
        time.sleep(30)
        self.step.genStep("Verify bfd state")
        retVal = self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp1_intf_to_default_vrf_vr_ip, \
                                       remote_ip=self.default_vrf_vr_intf_to_sp1_ip, \
                                       local_intf=self.sp1_intf_to_default_vrf_vr, state="Up")
        logging.info(retVal)
        session_uptime1 = retVal['sessionUpTime']
        logging.info("BFD Session Uptime Before Changing Timers: session_uptime1: %s" % session_uptime1)

        self.step.genStep("Verify negotiated timers and detect multiplier on sp before changing them")
        act_sp_received_detect_multiplier = retVal['negotiatedDetectionMultiplier']
        act_sp_negotiated_tx_interval = retVal['negotiatedTxInterval'] / 1000

        exp_sp_received_detect_multiplier = vr_detect_multiplier
        exp_sp_negotiated_tx_interval = max(sp_tx_interval, vr_rx_interval)
        assert_true(act_sp_received_detect_multiplier == exp_sp_received_detect_multiplier)
        assert_true(act_sp_negotiated_tx_interval == exp_sp_negotiated_tx_interval)

        self.step.genStep("Modify timers on peer VR %s" % self.sp1_default_vrf_vr)
        vr_rx_interval = 600
        vr_tx_interval = 600
        vr_detect_multiplier = 4
        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.default_vrf_vr_intf_to_sp1],
                      interval=vr_tx_interval, min_rx=vr_rx_interval, multiplier=vr_detect_multiplier, ospf_pr=self.ospf_pr_id)

        self.step.genStep("Verify ospf neighbor state after timers change")
        assert_true(self.isOspfNeighborsStateFull(self.sp1, segment=self.default_vrf, neighbors=[self.rtr_id_vr]))

        self.step.genStep("Verify bfd state")
        retVal = self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp1_intf_to_default_vrf_vr_ip, \
                                       remote_ip=self.default_vrf_vr_intf_to_sp1_ip, \
                                       local_intf=self.sp1_intf_to_default_vrf_vr, state="Up")
        logging.info(retVal)
        session_uptime2 = retVal['sessionUpTime']
        logging.info("BFD Session Uptime After Changing Timers: session_uptime2: %s" % session_uptime2)

        assert_true(session_uptime2 > session_uptime1, "BFD session uptime after timer change on peer is not greater"
                                                       "than BFD session uptime before timer change, indicating session might have flapped")

        # Verify that new timers are negotiated correctly
        self.step.genStep("Verify new negotiated timers and detect multiplier on sp")
        act_sp_received_detect_multiplier = retVal['negotiatedDetectionMultiplier']
        act_sp_negotiated_tx_interval = retVal['negotiatedTxInterval'] / 1000

        exp_sp_received_detect_multiplier = vr_detect_multiplier
        exp_sp_negotiated_tx_interval = max(sp_tx_interval, vr_rx_interval)
        assert_true(act_sp_received_detect_multiplier == exp_sp_received_detect_multiplier)
        assert_true(act_sp_negotiated_tx_interval == exp_sp_negotiated_tx_interval)

    def tearDown(self):
        for sp in self.sps:
            self.enable_bfd_globally(sp, enable=False)
