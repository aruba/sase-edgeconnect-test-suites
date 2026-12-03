import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_snat_dnat_and_dest_port_translation
]
class TestSNATAndDNATOnLanFromLanToWanPortTranslation(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-50268:For LAN to WAN traffic test SNAT+DNAT and destination port translation
    author: Roxanne
    """
    def init(self):
        self.pool_name = "pool1"
        #self.pool_subnet = "<redacted-ip>/32"
        self.pool_subnet = (lab_credentials.get('ip_2907') + "/32")
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = self.pool_name
        #self.trans_dst = "<redacted-ip>/32"
        self.trans_dst = (lab_credentials.get('ip_2911') + "/32")
        self.nat_ip = (lab_credentials.get('ip_2907'))
        self.dst_port = "6001"
        self.trans_dport = "5001"
        self.proto = "tcp"
        self.use_nat_pool = True

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)

    def sendTraffic(self):
        self.tga['tgsess'].execute('nohup iperf -s -p %s &' % self.trans_dport)
        self.tgb['tgsess'].execute('nohup iperf -c %s -t 1000 -b 10.000000M -p %s &' % (self.tga['datapath_ip'], self.dst_port))
        self.step.genStep("Send traffic already")
        time.sleep(90)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tga['tgsess'].execute('killall iperf')
        self.tgb['tgsess'].execute('killall iperf')

    def addStaticRoute(self):
        self.step.genStep("Add a static route without next hop and interface and advertise it to Ecorg Peers")
        #self.spsessions[0].execute("subnet %s %s" % (self.pool_subnet, self.advertize))
        #self.spsessions[1].execute("subnet %s %s" % (self.trans_dst, self.advertize))
        self.spsessions[0].execute("subnet %s segment Default nexthop %s interface lan0 %s" % (self.pool_subnet, self.tb_para['tgb1-eth1'], self.advertize))
        self.spsessions[1].execute("subnet %s segment Default nexthop %s interface lan0 %s" % (self.trans_dst, self.tb_para['tga1-eth1'], self.advertize))

    def restoreStaticRoute(self):
        self.step.genStep("Restore static route")
        #self.spsessions[0].execute("no subnet %s" % self.pool_subnet)
        #self.spsessions[1].execute("no subnet %s" % self.trans_dst)
        self.spsessions[0].execute("no subnet %s segment Default nexthop %s interface lan0" % (self.pool_subnet, self.tb_para['tgb1-eth1']))
        self.spsessions[1].execute("no subnet %s segment Default nexthop %s interface lan0" % (self.trans_dst, self.tb_para['tga1-eth1']))

    def verifyFlow(self):
        self.step.genStep("Verify NAT info on Appliance B: LAN SNAT")
        details_all = self.getFlowDetailRest(self.nat_ip, self.trans_dst.split("/")[0], self.trans_dport, self.sps[0])['NAT']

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

        self.step.genStep("Verify NAT info on Appliance B: LAN DNAT")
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

        self.step.genInfo("Verify Original Port: Actual: %s, Expected: %s." % (details['Original Port'], self.trans_dport))
        assert_equal(details['Original Port'], self.trans_dport)

        self.step.genInfo("Verify  NAT Port: Actual: %s, Expected: %s." % (details['NAT Port'], self.dst_port))
        assert_equal(details['NAT Port'], self.dst_port)

    def test_snat_dnat_and_dest_port_translation(self):
        self.systemVxoaBranchNatTemp()
