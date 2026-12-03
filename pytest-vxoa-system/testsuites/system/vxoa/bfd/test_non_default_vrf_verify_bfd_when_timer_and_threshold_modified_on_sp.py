import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_bfd,
    pytest.mark.test_non_default_vrf_verify_bfd_when_timer_and_threshold_modified_on_sp
]
class TestNonDefaultVrfVerifyBfdWhenTimerAndThresholdModifiedOnSp(SystemVxoaVrfBfdTemp, TestCase):
    """
    Verify BFD session when BFD timer and threshold values are modifed on SP with traffic on in Non-Default segment.
    VXOA-XXXXX  
    author: lab_user
    """

    def init(self):
        self.rtr_id_sp = self.sp1_lo1_ip
        self.rtr_id_vr = self.vr_lbk_ips[0][1]
        self.ospf_area_sp = '0.0.0.0'
        self.ospf_area_vr = 0
        self.ospf_pr_id = 100
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_red_vrf_vr)
        self.red_vrf_vr_intf_to_sp1_nw = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.red_vrf_vr_intf_to_sp1_nw = self.red_vrf_vr_intf_to_sp1_nw.split("/")[0]
        self.ospf_wildcard_mask24 = '0.0.0.255'
        self.vr_ospf_config = {
            'process_id': self.ospf_pr_id,
            'router_id': self.rtr_id_vr,
            'redistribute': [],
            'networks': [
                [self.red_vrf_vr_intf_to_sp1_nw, self.ospf_wildcard_mask24, self.ospf_area_vr]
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

    def test_non_default_vrf_verify_bfd_when_timer_and_threshold_modified_on_sp(self):
        sp_rx_interval = 300
        sp_tx_interval = 300
        sp_detect_multiplier = 3
        for sp in self.sps:
            self.enable_bfd_globally(sp, segment=self.red_vrf, min_rx=sp_rx_interval, \
                                     min_tx=sp_tx_interval, multiplier=sp_detect_multiplier)

        self.step.genStep("Configure OSPF on appliance %s for segment %s" % (self.sp1['name'], self.red_vrf))
        self.enable_ospf_sp(self.sp1, segment=self.red_vrf, rtr_id=self.rtr_id_sp,
                            redist_map=self.red_ospf_rtmap)
        self.add_ospf_area_sp(self.sp1, segment=self.red_vrf, area=self.ospf_area_sp)
        self.config_ospf_intfs_sp(self.sp1, self.sp1_intf_to_red_vrf_vr, segment=self.red_vrf)

        self.step.genStep("Configure OSPF on VR %s" % self.sp1_red_vrf_vr)
        self.config_ospf_vr(self.vrs[1]['vr_sess'], config=self.vr_ospf_config)

        vr_tx_interval = 300
        vr_rx_interval = 300
        vr_detect_multiplier = 3
        self.config_bfd_vr(self.vrs[1]['vr_sess'], intf_list=[self.red_vrf_vr_intf_to_sp1], ospf_pr=self.ospf_pr_id)

        time.sleep(30)
        self.step.genStep("Verify ospf neighbor state before timers change")
        assert_true(self.isOspfNeighborsStateFull(self.sp1, segment=self.red_vrf, neighbors=[self.rtr_id_vr]))

        self.step.genStep(
            "Wait for 200 more seconds so that bfd session uptime increases and helps in later for comparison")
        time.sleep(200)
        self.step.genStep("Verify bfd state")
        retVal = self.verify_bfd_state(self.sp1, segment=self.red_vrf, local_ip=self.sp1_intf_to_red_vrf_vr_ip, \
                                       remote_ip=self.red_vrf_vr_intf_to_sp1_ip, \
                                       local_intf=self.sp1_intf_to_red_vrf_vr, state="Up")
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

        sp_rx_interval = 600
        sp_tx_interval = 600
        self.step.genStep("Modify timers on appliance %s" % self.sp1['name'])
        self.enable_bfd_globally(self.sp1, segment=self.red_vrf, min_rx=sp_rx_interval, \
                                 min_tx=sp_tx_interval, multiplier=sp_detect_multiplier)

        time.sleep(30)
        # Commenting below block of code because when timers are changed on sp, bfd session and
        # client session will be reset, because of dependency on metaswitch code and its current implementation.
        # Please refer VXOA-61633. Balaji Rangasamy has told he has opened case with metaswitch, so if they change
        # the current behavior, then scd cript changes are needed here and probably unblocking following block will do.
        # self.step.genStep("Verify that bfd session is not flapped")
        # time.sleep(5)
        # retVal = self.verify_bfd_state(self.sp1, segment=self.red_vrf, local_ip=self.sp1_intf_to_red_vrf_vr_ip, \
        #         remote_ip=self.red_vrf_vr_intf_to_sp1_ip, \
        #         local_intf=self.sp1_intf_to_red_vrf_vr, state="Up")
        # session_uptime2 = retVal['sessionUpTime']
        # logging.info("session_uptime2: %s" % session_uptime2)
        # assert_true(session_uptime2 > (session_uptime1 + 5), "BFD has gone down when timers changed on peer")

        self.step.genStep("Verify ospf neighbor state after timers change")
        assert_true(self.isOspfNeighborsStateFull(self.sp1, segment=self.red_vrf, neighbors=[self.rtr_id_vr]))

        self.step.genStep("Verify bfd state")
        retVal = self.verify_bfd_state(self.sp1, segment=self.red_vrf, local_ip=self.sp1_intf_to_red_vrf_vr_ip, \
                                       remote_ip=self.red_vrf_vr_intf_to_sp1_ip, \
                                       local_intf=self.sp1_intf_to_red_vrf_vr, state="Up")

        logging.info(retVal)
        session_uptime2 = retVal['sessionUpTime']
        logging.info("BFD Session Uptime After Changing Timers: session_uptime2: %s" % session_uptime2)

        assert_true(session_uptime2 < session_uptime1, "BFD session uptime after timer change is not less "
                                                       "than BFD session uptime before timer change, indicating session might not have flapped")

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
            self.enable_bfd_globally(sp, segment=self.red_vrf, enable=False)
