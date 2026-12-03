import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_dest_nat_enable_ospf_enable_ospf_redistribution,
    pytest.mark.datapath_branch_nat_mini
]
class TestDestinationNATEnableOSPFEnableOSPFRedistribution(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53361: Enable ospf with d-nat configured and ospf re-distribution enabled. Verify if the routing and NAT works
    author: Roxanne
    """
    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVB', 'AutoSFW4-ECVC']
        self.tgs = createSpecificTgInfos(['tgb1', 'tgc1'], 'full')
        self.tgb = self.tgs[0]  # Traffic Client B
        self.tgc = self.tgs[1]  # Traffic Server C

    def init(self):
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.direction = "inbound"
        self.src_subnet = ("0.0.0.0/0")
        self.dst_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.trans_src = ""
        self.trans_dst = self.tgb['datapath_ip'] + '/32'

    def configNATPool(self, sp):
        pass

    def sendTraffic(self):
        assert_true(self.verifyFlowsCount(0, self.tgc['datapath_ip'], self.nat_ip))
        self.step.genStep("Send ping traffic from tgc to nat ip.")
        self.step.genInfo(self.tgc['tgsess'].execute('ping %s &' % self.nat_ip))
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgc['tgsess'].execute('killall -9 ping')

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details = self.getFlowDetailRest(self.tgc['datapath_ip'], self.nat_ip, '0', self.sps[0])['NAT'][self.tab]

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

    def createTunnels(self):
        spb_wan0 = self.tb_para['ecvb-wan0-ip']
        spc_wan0 = self.tb_para['ecvc-wan0-ip']
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create a new tunnel between appliances.')
        for i, sess in enumerate(self.spsessions):
            local_ip = spb_wan0 if i == 0 else spc_wan0
            remote_ip = spc_wan0 if i == 0 else spb_wan0
            sess.execute("interface tunnel %s create %s %s 32 auto udp" % (self.tunnel_names[i], local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % self.tunnel_names[i])

    def test_dest_nat_enable_ospf_enable_ospf_redistribution(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.enableOSPF()
        self.checkOSPFStatus()
        self.verifyOSPFPeerLearnt()
        self.checkSubnetLearnt("ospf")
        self.configureRedistribution("ospf", enable=True)
        self.checkSubnetLearntFromRemote("ospf", enable=True)
