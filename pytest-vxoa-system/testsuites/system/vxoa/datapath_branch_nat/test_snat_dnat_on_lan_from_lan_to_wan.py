import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_snat_dnat_on_lan_from_lan_to_wan
]
class TestSNATAndDNATOnLanFromLanToWan(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-50267:For LAN to WAN traffic test SNAT+DNAT on lan
    author: Roxanne
    """
    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = self.pool_name
        self.trans_dst = (lab_credentials.get('ip_0135') + "/32")
        self.use_nat_pool = True

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)

    def addStaticRoute(self):
        self.step.genStep("Add a static route without next hop and interface and advertise it to Ecorg Peers")
        self.spsessions[0].execute("subnet %s %s" % (self.pool_subnet, self.advertize))
        self.spsessions[1].execute("subnet %s %s" % (self.trans_dst, self.advertize))

    def restoreStaticRoute(self):
        self.step.genStep("Restore static route")
        self.spsessions[0].execute("no subnet %s" % self.pool_subnet)
        self.spsessions[1].execute("no subnet %s" % self.trans_dst)

    def verifyFlow(self):
        self.step.genStep("Verify NAT SNAT info")
        details_all = self.getFlowDetailRest(self.nat_ip, self.trans_dst.split("/")[0], '0', self.sps[0])['NAT']

        self.tab = "LAN SNAT"
        self.nat_type = "source-nat"

        details = details_all[self.tab]
        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
        assert_equal(details['Original IP'], self.src_subnet.split("/")[0])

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

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.tga['datapath_ip']))
        assert_equal(details['NAT IP'], self.tga['datapath_ip'])

        self.step.genInfo(
            "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.trans_dst.split("/")[0]))
        assert_equal(details['Original IP'], self.trans_dst.split("/")[0])

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

    def test_snat_dnat_on_lan_from_lan_to_wan(self):
        self.systemVxoaBranchNatTemp()
