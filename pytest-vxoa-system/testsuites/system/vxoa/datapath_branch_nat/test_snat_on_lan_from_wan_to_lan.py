import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_snat_on_lan_from_wan_to_lan
]
class TestSNATOnLanFromWanToLan(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53410:For WAN to LAN traffic test SNAT
    author: Roxanne
    """
    def init(self):
        self.direction = "inbound"
        self.src_subnet = self.tga['datapath_ip'] + '/32'
        self.dst_subnet = self.tgb['datapath_ip'] + '/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def addStaticRoute(self):
        self.step.genStep("Add a static route without next hop and interface and advertise it to Ecorg Peers")
        self.spsessions[0].execute("subnet %s %s" % (self.trans_src, self.advertize))
        time.sleep(10)

    def restoreStaticRoute(self):
        self.step.genStep("Restore static route")
        self.spsessions[0].execute("no subnet %s" % self.trans_src)

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)

    def sendTraffic(self):
        self.abortTraffic()
        assert_true(self.verifyFlowsCount(0, self.nat_ip, self.tgb['datapath_ip']))
        self.step.genStep("Send ping traffic from tga1 to tgb1.")
        self.step.genInfo(self.tga['tgsess'].execute('nohup ping %s &' % self.tgb['datapath_ip']))
        time.sleep(3)

    def verifyFlow(self):
        self.step.genStep("Verify NAT SNAT info")
        details_all = self.getFlowDetailRest(self.tgb['datapath_ip'], self.tga['datapath_ip'], '0', self.sps[0])
        details = details_all['NAT'][self.tab]
        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo(
            "Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo(
            "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
        assert_equal(details['Original IP'], self.src_subnet.split("/")[0])

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

    def test_snat_on_lan_from_wan_to_lan(self):
        self.systemVxoaBranchNatTemp()