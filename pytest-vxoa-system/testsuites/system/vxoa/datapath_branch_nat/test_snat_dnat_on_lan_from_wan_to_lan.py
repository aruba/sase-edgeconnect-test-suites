import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_snat_dnat_on_lan_from_wan_to_lan
]
class TestSNATDNATOnLanFromWanToLan(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53411: For WAN to LAN traffic test SNAT+DNAT
    author: Roxanne
    """
    def init(self):
        self.direction = "inbound"
        self.src_subnet = self.tga['datapath_ip'] + '/32'
        #self.dst_subnet = "<redacted-ip>/32"
        #self.trans_src = "<redacted-ip>/32"
        self.dst_subnet = (lab_credentials.get('ip_2907') + "/32")
        self.trans_src = (lab_credentials.get('ip_2907') + "/32")
        self.nat_ip = (lab_credentials.get('ip_2907'))
        self.trans_dst = self.tgb['datapath_ip'] + '/32'

    def configNATPool(self, sp):
        pass

    def addStaticRoute(self):
        self.step.genStep("Add a static route without next hop and interface and advertise it to Ecorg Peers")
        #self.spsessions[0].execute("subnet %s %s" % (self.trans_src, self.advertize))
        self.spsessions[0].execute("subnet %s segment Default nexthop %s interface lan0 %s" % (self.trans_src, self.tb_para['tgb1-eth1'], self.advertize))
        time.sleep(10)

    def restoreStaticRoute(self):
        self.step.genStep("Restore static route")
        #self.spsessions[0].execute("no subnet %s" % self.trans_src)
        self.spsessions[0].execute("no subnet %s segment Default nexthop %s interface lan0" % (self.trans_src, self.tb_para['tgb1-eth1']))

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)

    def sendTraffic(self):
        self.abortTraffic()
        assert_true(self.verifyFlowsCount(0, self.nat_ip, self.nat_ip))
        self.step.genStep("Send ping traffic from tga1 to tgb1.")
        self.step.genInfo(self.tga['tgsess'].execute('nohup ping %s &' % self.nat_ip))
        time.sleep(60)

    def verifyFlow(self):
        self.step.genStep("Verify NAT SNAT info")
        details_all = self.getFlowDetailRest(self.tga['datapath_ip'], self.nat_ip, '0', self.sps[0])['NAT']
        details = details_all[self.tab]
        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo(
            "Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo(
            "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tga['datapath_ip']))
        assert_equal(details['Original IP'], self.tga['datapath_ip'])

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        self.step.genStep("Verify NAT DNAT info")
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"

        details = details_all[self.tab]
        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo(
            "Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo(
            "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tgb['datapath_ip']))
        assert_equal(details['Original IP'], self.tgb['datapath_ip'])

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

    def test_snat_dnat_on_lan_from_wan_to_lan(self):
        self.systemVxoaBranchNatTemp()