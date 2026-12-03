import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_source_nat_enable_nat_pat_ip_first_then_port
]
class TestSourceNATEnableNatPatIPfirstThenPort(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53347:Verify that when nat+pat is enabled, all the IPs are used first for natting and then port translation starts
    author: Roxanne
    """

    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = self.pool_name
        self.dst_port = "6001"
        self.proto = "udp"
        self.pat = 1
        self.use_nat_pool = True

    def test_source_nat_enable_nat_pat_ip_first_then_port(self):
        self.systemVxoaBranchNatTemp()

    def sendTraffic(self):
        self.tga['tgsess'].execute('nohup iperf -s -u -p %s &' % self.dst_port)
        self.tgb['tgsess'].execute(
            'nohup iperf -c %s -t 600 -b 20.000000M -u -p %s &' % (self.tga['datapath_ip'], self.dst_port))
        self.step.genStep("Send traffic already")
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tga['tgsess'].execute('pkill -9 iperf')
        self.tgb['tgsess'].execute('pkill -9 iperf')

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details = self.getFlowDetailRest(self.nat_ip, self.tga['datapath_ip'], self.dst_port, self.sps[0])['NAT'][self.tab]
        self.step.genInfo(
                "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tgb['datapath_ip']))
        assert_equal(details['Original IP'], self.tgb['datapath_ip'])
        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)
        self.step.genInfo(
            "Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)