import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_source_nat_enable_ospf_disable_ospf_redistribution
]
class TestSourceNATEnableOSPFDisableOSPFRedistribution(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53356: Enable ospf with s-nat configured and ospf re-distribution disabled. Verify if the routing and NAT works
    author: Roxanne
    """
    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVB', 'AutoSFW4-ECVC']
        self.tgs = createSpecificTgInfos(['tgb1', 'tgc1'], 'full')
        self.tgb = self.tgs[0]  # Traffic Client B
        self.tgc = self.tgs[1]  # Traffic Server C

    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tgc['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_source_nat_enable_ospf_disable_ospf_redistribution(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.enableOSPF()
        self.checkOSPFStatus()
        self.verifyOSPFPeerLearnt()
        self.checkSubnetLearnt("ospf")
        self.configureRedistribution("ospf", enable=False)
        self.checkSubnetLearntFromRemote("ospf", enable=False)

    def sendTraffic(self):
        self.abortTraffic()
        assert_true(self.verifyFlowsCount(0, self.tgb['datapath_ip'], self.tgc['datapath_ip']))
        self.step.genStep("Send ping traffic from tgb1 to tgc1.")
        self.tgb['tgsess'].execute('nohup ping %s &' % self.tgc['datapath_ip'])
        time.sleep(3)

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
        self.tunnel_names = ["pass-through"]


