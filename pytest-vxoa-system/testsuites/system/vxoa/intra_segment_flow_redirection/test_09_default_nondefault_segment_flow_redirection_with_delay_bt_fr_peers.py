import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_intra_segment_flow_redirection,
    pytest.mark.test_09_default_nondefault_segment_flow_redirection_with_delay_bt_fr_peers
]
class TestDefaultNonDefaultSegmentFLowRedirectionWithDelayBtFRPeers(VxoaIntraSegmentFlowRedirectionVrfTemp, TestCase):
    """
    VXOA-58540: Validate flow redirection type1 asymmetry in default/non-default segments by introducing the delay between the FR peers
    author: gboga
    Feature: intra_segment_flow_redirection
    test steps:
                1. Run the setup test case before running this test case.
                2. configure flow direction on wan0 interface on appliance A and B with delay 20ms
                3. set latency 30 on wanem interfaces eth1 and eth2 which is more than delay between Flow redirection peers 20
                4. send ssh traffic from TGD to TGA
                5. verify flow redirection should not happen
                6. set latency 5 on wanem interfaces eth1 and eth2 which is less than delay between Flow redirection peers 20
                7. verify flow redirection should happen
                8. revert latency on wanem interface to default i.e 0
    supported version: 9.4.1
    """
    def init(self):

        self.default_segment_id = 0
        self.red_segment_id = self.get_segment_id(self.red_segment)
        self.default_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.default_segment, zone_name=self.default_zone)
        self.red_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.default_zone)
        self.expected_flow_details_no_flow_redirection = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[2]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'No'}]

        self.expected_flow_details_no_flow_redirection_b = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'None'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'No'}]

        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.tb_params["ECVB-WAN0"]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}]

        self.expected_flow_details_no_flow_redirection_red = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[2]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'No'}]

        self.expected_flow_details_no_flow_redirection_red_b = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'None'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'No'}]

        self.expected_flow_details_red = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.tb_params["ECVB-WAN0"]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}]

        self.wanemsession = createWanemCliSession()
        self.port = 22
        self.flow_redirection_interface = "wan0"
        self.flow_redirection_data = {
            # SP
            '0': {
                "flow_redir": True,
                "interface": self.flow_redirection_interface,
                "peerIPStatusList": [
                    {
                        "peerIP": self.tb_params["ECVB-WAN0"]
                    }
                ],
                "wait_time": 20
            },
            '1': {
                "flow_redir": True,
                "interface": self.flow_redirection_interface,
                "peerIPStatusList": [
                    {
                        "peerIP": self.tb_params["ECVA-WAN0"]
                    }
                ],
                "wait_time": 20
            }
        }
        self.default_flow_redirection_interface = self.drive_data["flow_redirection_interface"][0]
        self.default_flow_redirection_data = {
            # SP
            '0': {
                "flow_redir": True,
                "interface": self.default_flow_redirection_interface,
                "peerIPStatusList": [
                    {
                        "peerIP": self.drive_data["flow_redirect_ips"][1]
                    }
                ],
                "wait_time": 50
            },
            '1': {
                "flow_redir": True,
                "interface": self.default_flow_redirection_interface,
                "peerIPStatusList": [
                    {
                        "peerIP": self.drive_data["flow_redirect_ips"][0]
                    }
                ],
                "wait_time": 50
            }
        }

    def test_09_default_nondefault_segment_flow_redirection_with_delay_bt_fr_peers(self):

        self.init()
        self.step.genInfo("Configure flow redirection on appliance A and B")
        self.configFlowRedirection(self.flow_redirection_data)
        time.sleep(40)
        self.step.genStep("validate flow redirection in default segment with introducing delay between FR peers")
        self.step.genStep("Creating LATENCY of 30ms on ETH1 & ETH2 which is more than wait time between FR peers 20")
        self.createDelayLoss(session=self.wanemsession, enable_delay=True, delay="90", interfaces=['eth1', 'eth2'], using_kwanem=True)
        time.sleep(60)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        time.sleep(20)
        self.step.genInfo("verify flow redirection should not happen in default segment")
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp4, port=self.port, multiple_details=True, expected_flow_details=self.expected_flow_details_no_flow_redirection))
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp2, port=self.port, multiple_details=True, expected_flow_details=self.expected_flow_details_no_flow_redirection_b))
        self.abortSshLogin(self.tgs[1])
        time.sleep(300)
        self.step.genStep("Creating LATENCY of 5ms on ETH1 & ETH2 which is less than wait time between FR peers 20")
        self.createDelayLoss(session=self.wanemsession, enable_delay=True, delay="5", interfaces=['eth1', 'eth2'], using_kwanem=True)
        time.sleep(60)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        pkts = self.getTotalPkts(self.allspsessions[0], 0)
        self.sshLogin(self.tgs[1], self.tgs[0])
        self.step.genInfo("verify flow redirection should happen in default segment")
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=self.port, multiple_details=True, expected_flow_details=self.expected_flow_details))
        time.sleep(5)
        self.verifyFlowRedirection(self.allspsessions[0], 0, 1, pkts)
        self.abortSshLogin(self.tgs[1])

        self.step.genStep("remove the latency added in wanem on ETH1 & ETH2")
        self.createDelayLoss(session=self.wanemsession, enable_delay=True, delay="0", interfaces=['eth1', 'eth2'], using_kwanem=True)
        time.sleep(60)

        self.step.genStep("validate flow redirection in non default(red) segment with introducing delay between FR peers")
        self.step.genStep('update red segment in deployment pages of appliances A, B and D')
        for sp in [self.sps[0], self.sps[1], self.sps[3]]:
            output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            # logger.info(self.output)
            if output["modeIfs"][0]["ifName"] == "lan0":
                output["modeIfs"][0]["applianceIPs"][0]["vrf"] = self.red_segment_id
                output["modeIfs"][0]["applianceIPs"][1]["vrf"] = self.red_segment_id
                output["modeIfs"][0]["applianceIPs"][0]["zone"] = self.red_segment_default_zone_id
                output["modeIfs"][0]["applianceIPs"][1]["zone"] = self.red_segment_default_zone_id
                appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=output, sp=sp)
        time.sleep(120)
        self.step.genStep('Remove flow redirection on appliance A and B')
        self.removeFlowRedirection(self.sps[0:2])
        self.step.genInfo("Configure flow redirection on appliance A and B")
        self.configFlowRedirection(self.flow_redirection_data)
        time.sleep(90)
        self.step.genStep('Remove vrrp on appliance A and B')
        self.removeVRRPByRest(self.sps[0:2])
        self.step.genInfo("Configure vrrp on appliance A and B in %s segment. B is master and A is backup" % self.red_segment)
        self.configVRRPByRest(self.vrrp_cfg)
        time.sleep(120)

        self.step.genStep("Creating LATENCY of 30ms on ETH1 & ETH2 which is more than wait time between FR peers 20")
        self.createDelayLoss(session=self.wanemsession, enable_delay=True, delay="90", interfaces=['eth1', 'eth2'], using_kwanem=True)
        time.sleep(60)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        time.sleep(20)
        self.step.genInfo("verify flow redirection should not happen in non default(red) segment")
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp4, port=self.port, multiple_details=True, expected_flow_details=self.expected_flow_details_no_flow_redirection_red))
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp2, port=self.port, multiple_details=True, expected_flow_details=self.expected_flow_details_no_flow_redirection_red_b))
        self.abortSshLogin(self.tgs[1])
        time.sleep(300)

        self.step.genStep("Creating LATENCY of 5ms on ETH1 & ETH2 which is less than wait time between FR peers 20")
        self.createDelayLoss(session=self.wanemsession, enable_delay=True, delay="5", interfaces=['eth1', 'eth2'], using_kwanem=True)
        time.sleep(60)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        pkts = self.getTotalPkts(self.allspsessions[0], 0)
        self.sshLogin(self.tgs[1], self.tgs[0])
        self.step.genInfo("verify flow redirection should happen in default segment")
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=self.port, multiple_details=True, expected_flow_details=self.expected_flow_details_red))
        time.sleep(5)
        self.verifyFlowRedirection(self.allspsessions[0], 0, 1, pkts)
        self.abortSshLogin(self.tgs[1])

    def tearDown(self):
        try:
            self.step.genStep("remove the latency added in wanem on ETH1 & ETH2")
            self.createDelayLoss(session=self.wanemsession, enable_delay=True, delay="0", interfaces=['eth1', 'eth2'], using_kwanem=True)
            self.step.genInfo("Configure flow redirection on appliance A and B")
            self.configFlowRedirection(self.default_flow_redirection_data)
            self.step.genStep('update default segment in deployment pages of appliances A, B and D')
            for sp in [self.sps[0], self.sps[1], self.sps[3]]:
                output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
                # logger.info(self.output)
                if output["modeIfs"][0]["ifName"] == "lan0":
                    output["modeIfs"][0]["applianceIPs"][0]["vrf"] = self.default_segment_id
                    output["modeIfs"][0]["applianceIPs"][1]["vrf"] = self.default_segment_id
                    output["modeIfs"][0]["applianceIPs"][0]["zone"] = self.default_segment_default_zone_id
                    output["modeIfs"][0]["applianceIPs"][1]["zone"] = self.default_segment_default_zone_id
                    appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=output, sp=sp)
            self.step.genInfo("Configure vrrp on appliance A and B in %s segment. B is master and A is backup" % self.default_segment)
            self.configVRRPByRest(self.vrrp_cfg)
            self.step.genStep('kill all ssh from tgd and tga')
            self.abortSshLogin(self.tgs[1])
            self.step.genStep('Close all tg sessions')
            list(map(lambda x: x.close(), self.tgs))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




