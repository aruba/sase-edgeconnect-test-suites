import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_intra_segment_flow_redirection,
    pytest.mark.test_07_default_nondefault_segment_flow_redirection_with_vlan_interface
]
class TestDefaultNonDefaultSegmentFLowRedirectionWithVLANInterface(VxoaIntraSegmentFlowRedirectionVrfTemp, TestCase):
    """
    VXOA-58540: Validate flow redirection in default and non default segment with cluster vlan interface
    author: gboga
    Feature: intra_segment_flow_redirection
    test steps:
                1. Run the setup test case before running this test case.
                2. configure flow direction on lan1.1 vlan interface on appliance A and B
                3. send ssh traffic from TGD to TGA
                4. verify flow redirection on default segment in vlan interface
                5. update same non default(red) segment in deployment pages for Appliances A,B and D
                6. configure the vrrp in non default(red) segment
                6. verify flow redirection on non default segment in vlan interface

    supported version: 9.4.1
    """
    def init(self):

        self.default_segment_id = 0
        self.red_segment_id = self.get_segment_id(self.red_segment)
        self.default_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.default_segment, zone_name=self.default_zone)
        self.red_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.default_zone)

        self.expected_flow_details_default = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.drive_data["flow_redirect_vlan_ips"][1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}]

        self.expected_flow_details_red = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.drive_data["flow_redirect_vlan_ips"][1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}]

        self.port = 22
        self.flow_redirection_vlan_interface = "lan1.1"
        self.flow_redirection_data = {
            # SP
            '0': {
                "flow_redir": True,
                "interface": self.flow_redirection_vlan_interface,
                "peerIPStatusList": [
                    {
                        "peerIP": self.drive_data["flow_redirect_vlan_ips"][1]
                    }
                ],
                "wait_time": 50
            },
            '1': {
                "flow_redir": True,
                "interface": self.flow_redirection_vlan_interface,
                "peerIPStatusList": [
                    {
                        "peerIP": self.drive_data["flow_redirect_vlan_ips"][0]
                    }
                ],
                "wait_time": 50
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

    def test_07_default_nondefault_segment_flow_redirection_with_vlan_interface(self):

        self.init()
        self.step.genInfo("Configure flow redirection on appliance A and B on vlan lan1.1 interface")
        self.configFlowRedirection(self.flow_redirection_data)
        self.verifyClusterState(0, self.flow_redirection_vlan_interface)
        self.step.genStep("validate flow redirection in default segment with vlan interface")
        self.step.genInfo("get the flow counter details before ssh connection")
        pkts = self.getTotalPkts(self.allspsessions[0], 0)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=self.port, multiple_details=True, expected_flow_details=self.expected_flow_details_default))
        time.sleep(5)
        self.step.genInfo("get the flow counter details after ssh connection")
        self.verifyFlowRedirection(self.allspsessions[0], 0, 1, pkts)
        self.abortSshLogin(self.tgs[1])


        self.step.genStep("validate flow redirection in non default(red) segment with vlan lan1.1 interface")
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
        self.step.genStep('Remove vrrp on appliance A and B')
        self.removeVRRPByRest(self.sps[0:2])
        self.step.genInfo("Configure vrrp on appliance A and B in %s segment. B is master and A is backup" % self.red_segment)
        self.configVRRPByRest(self.vrrp_cfg)
        time.sleep(120)

        self.step.genInfo("get the flow counter details before ssh connection")
        pkts = self.getTotalPkts(self.allspsessions[0], 0)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=self.port, multiple_details=True, expected_flow_details=self.expected_flow_details_red))
        time.sleep(5)
        self.step.genInfo("get the flow counter details after ssh connection")
        self.verifyFlowRedirection(self.allspsessions[0], 0, 1, pkts)
        self.abortSshLogin(self.tgs[1])

    def tearDown(self):
        try:
            self.step.genInfo("Configure flow redirection on appliance A and B")
            self.configFlowRedirection(self.default_flow_redirection_data)
            self.verifyClusterState(0, self.default_flow_redirection_interface)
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




