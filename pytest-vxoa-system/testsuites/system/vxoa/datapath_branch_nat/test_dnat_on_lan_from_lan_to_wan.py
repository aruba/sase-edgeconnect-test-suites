import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_dnat_on_lan_from_lan_to_wan
]
class TestDNATOnLanFromLanToWan(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53409:For LAN to WAN traffic test DNAT on lan
    author: Roxanne
    """
    def init(self):
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.trans_src = ""
        self.trans_dst = self.tga['datapath_ip'] + '/32'

    def configNATPool(self, sp):
        pass

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)

    def sendTraffic(self):
        self.abortTraffic()
        assert_true(self.verifyFlowsCount(0, self.tgb['datapath_ip'], self.tga['datapath_ip']))
        self.step.genStep("Send ping traffic from tgb1 to tga1.")
        self.tgb['tgsess'].execute('nohup ping %s &' % self.nat_ip)
        time.sleep(3)

    def verifyFlow(self):
        self.step.genStep("Verify NAT DNAT info")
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
            "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.trans_dst.split("/")[0]))
        assert_equal(details['Original IP'], self.trans_dst.split("/")[0])

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

    def test_dnat_on_lan_from_lan_to_wan(self):
        self.systemVxoaBranchNatTemp()