import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_intra_segment_flow_redirection,
    pytest.mark.test_99_default_segment_flow_redirection_with_diff_MTU_pkt_sizes
]
class TestDefaultSegmentFLowRedirectionWithDiffMTUPktSizes(VxoaIntraSegmentFlowRedirectionVrfTemp, TestCase):
    """
    VXOA-58540: Validate flow redirection with different path MTU's and packet sizes and counters

    author: gboga
    Feature: intra_segment_flow_redirection
    test steps:
                1. Run the setup test case before running this test case.
                2. set MTU size as 900 on wanem interfaces eth1, eth2 and eth5
                3. send iperf traffic with different sizes(3000,900,600) from TGD to TGA
                4. verify the flows with different MTU sizes flow redirection is happening and check the counters incrementing
                5. revert the MTU size back to default 1500 on wanem for eth1, eth2 and eth5
    supported version: 9.4.1
    """
    def init(self):

        self.default_segment_id = 0
        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.drive_data["flow_redirect_ips"][1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}]
        self.wanemsession = createWanemCliSession()
        self.mtu_orig_size = 1500
        self.mtu_new_size = 900
        self.port = 5781

    def test_99_default_segment_flow_redirection_with_diff_MTU_pkt_sizes(self):

        self.init()
        self.step.genInfo("set MTU size on eth1, eth2 and eth5 of wanem to %s other than default MTU size %s" % (self.mtu_new_size, self.mtu_orig_size))
        self.wanemsession.execute("ifconfig eth1 mtu %s up" % self.mtu_new_size)
        result = self.wanemsession.execute("ifconfig eth1 | grep mtu").split(" ")[-1]
        assert_equal(str(self.mtu_new_size), result, "setting MTU configuration is failed on eth1 interface")
        self.wanemsession.execute("ifconfig eth2 mtu %s up" % self.mtu_new_size)
        result = self.wanemsession.execute("ifconfig eth2 | grep mtu").split(" ")[-1]
        assert_equal(str(self.mtu_new_size), result, "setting MTU configuration is failed on eth2 interface")
        self.wanemsession.execute("ifconfig eth5 mtu %s up" % self.mtu_new_size)
        result = self.wanemsession.execute("ifconfig eth5 | grep mtu").split(" ")[-1]
        assert_equal(str(self.mtu_new_size), result, "setting MTU configuration is failed on eth5 interface")
        time.sleep(30)

        self.step.genInfo("get the total pkts before sending traffic")
        pkts = self.getTotalPkts(self.allspsessions[0], 0)
        self.step.genInfo("send iperf traffic from TGD to TGA")
        self.step.genInfo("start server on TGA")
        self.tgs[0].execute("nohup iperf -s -p %s &" % self.port)
        self.step.genInfo("start client on TGD with packet size 3000")
        self.tgs[1].execute("nohup iperf -c %s -b 0.5m -p %s -t 120 -l 3000 &" % (self.dst_ip, self.port))
        time.sleep(3)
        self.verifyFlowRedirection(self.allspsessions[0], 0, 1, pkts)
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=self.port, multiple_details=True, expected_flow_details=self.expected_flow_details))
        self.step.genInfo("stop iperf on the client")
        self.tgs[1].execute("killall iperf")

        self.step.genInfo("get the total pkts before sending traffic")
        pkts = self.getTotalPkts(self.allspsessions[0], 0)
        self.step.genInfo("start client on TGD with packet size 900")
        self.tgs[1].execute("nohup iperf -c %s -b 0.5m -p %s -t 120 -l 900 &" % (self.dst_ip, self.port))
        time.sleep(3)
        self.verifyFlowRedirection(self.allspsessions[0], 0, 1, pkts)
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=self.port, multiple_details=True, expected_flow_details=self.expected_flow_details))
        self.step.genInfo("stop iperf on the client")
        self.tgs[1].execute("killall iperf")

        self.step.genInfo("get the total pkts before sending traffic")
        pkts = self.getTotalPkts(self.allspsessions[0], 0)
        self.step.genInfo("start client on TGD with packet size 600")
        self.tgs[1].execute("nohup iperf -c %s -b 0.5m -p %s -t 120 -l 600 &" % (self.dst_ip, self.port))
        time.sleep(3)
        self.verifyFlowRedirection(self.allspsessions[0], 0, 1, pkts)
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=self.port, multiple_details=True, expected_flow_details=self.expected_flow_details))
        self.step.genInfo("stop iperf on the client")
        self.tgs[1].execute("killall iperf")

    def tearDown(self):
        try:
            self.wanemsession.execute("ifconfig eth1 mtu %s up" % self.mtu_orig_size)
            self.wanemsession.execute("ifconfig eth2 mtu %s up" % self.mtu_orig_size)
            self.wanemsession.execute("ifconfig eth5 mtu %s up" % self.mtu_orig_size)
            self.step.genStep('kill all iperf from tgd and tga')
            list(map(lambda x: x.execute("killall iperf"), self.tgs))
            self.step.genStep('Close all tg sessions')
            list(map(lambda x: x.close(), self.tgs))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




