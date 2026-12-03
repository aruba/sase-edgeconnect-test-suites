import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_configure_overlapping_subnets_with_snat
]
class TestConfigureOverlappingSubnetsWithSNAT(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53348: Configure the overlapping subnets with s-nat and verify the behavior
    Steps:
    tga2 and tgb2 must have same datapath IP(overlapping ip)
    ecva-wan1 and ecvb-wan1 must have same ip(overlapping ip)
    1. Configure GRE tunnel between ecva and ecvb
    2. Disable subnet sharing on both(ecva, ecvb)
    3. Add static route
        subnet <redacted-ip>/32 on ecvb
    4. configure outbound(l2w) nat rule on ecvb
       prio     dir         src sub             dst sub         src trans
       10       Outbound    <redacted-ip>/32     <redacted-ip>/32   <redacted-ip>/32
    5. configure inbound(w2l) nat rule on ecva
       prio     dir         src sub             dst sub         dst trans
       10       Inbound     <redacted-ip>/32     <redacted-ip>/32   <redacted-ip>/32
    6. Verify the NAT rule using tunbug nf7/nf9 on ecva and ecvb
    7. Send ping traffic to <redacted-ip> from tgb2
    8. Verify flow using tunbug command,(tunbug 722 then tunbug 723)
    9. Verify flow details(src: <redacted-ip>, dst: <redacted-ip>, port: 0) on ecvb
       Verify Src NAT translation details on ecvb.
        LAN SNAT
        NAT type            source-nat
        NAT direction       outbound
        NAT IP              <redacted-ip>
        Original IP         <redacted-ip>
        Ingress interface   4
        Priority            10
    10. Restore the configuration

    author: Roxanne
    """
    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVB', 'AutoSFW4-ECVA']
        self.tgs = createSpecificTgInfos(['tgb2', 'tga2'], 'full')
        self.tgb = self.tgs[0]  # Traffic Client B
        self.tga = self.tgs[1]  # Traffic Server A

    def init(self):
        self.src_subnet = self.tga['datapath_ip'] + '/32'  # tgb-eth1 should be <redacted-ip>, same as tga-eth1
        self.dst_subnet = (lab_credentials.get('ip_2911') + "/32")
        self.dst_ip = (lab_credentials.get('ip_2911'))
        self.trans_src = (lab_credentials.get('ip_2907') + "/32")
        self.trans_dst = ""
        self.nat_ip = (lab_credentials.get('ip_2907'))

    def test_configure_overlapping_subnets_with_snat(self):
        self.interface = "lan1"
        self.systemVxoaBranchNatTemp()

    def configNATPool(self, sp):
        pass

    def before(self):
        self.tgb['tgsess'].execute(('ifconfig eth1 {} netmask 255.255.255.0 up').format(self.tb_para['tga2-eth1']))
        self.tgb['tgsess'].execute(('ip route add 0.0.0.0/0 via {} dev eth1').format(self.tb_para['ecva-lan1-ip']))

    def configureProtocals(self):
        self.direction = "inbound"
        self.interface = "any"
        self.trans_src = ""
        self.trans_dst = self.tga['datapath_ip'] + '/32'
        self.spsessions[1].execute("subnet %s %s" % (self.dst_subnet, self.advertize))
        time.sleep(3)
        self.configNATRule(self.sps[1])
        self.checkRuleCreatedByTunbug(self.spsessions[1])
        self.direction = "outbound"

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='disable')
        configLocalSubnetsSharing(self.spsessions[1], status='disable')
        time.sleep(10)

    def createTunnels(self):
        spb_wan1 = self.tb_para['ecvb-wan1-ip']
        spa_wan1 = self.tb_para['ecva-wan1-ip']
        self.tunnel_names = ["b2a", "a2b"]
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create a new tunnel between appliances.')
        for i, sess in enumerate(self.spsessions):
            local_ip = spb_wan1 if i == 0 else spa_wan1
            remote_ip = spa_wan1 if i == 0 else spb_wan1
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (self.tunnel_names[i], local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % self.tunnel_names[i])

    def sendTraffic(self):
        assert_true(self.verifyFlowsCount(0, self.nat_ip, self.dst_ip))
        time.sleep(60)
        self.step.genStep("Send ping traffic from tgb2 to tga2.")
        self.tgb['tgsess'].execute('nohup ping {} &'.format(self.dst_ip))  # need to restart traffic if it shows passthrough
        time.sleep(60)

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.nat_ip, self.dst_ip, '0', self.sps[0])
        details = details_all['NAT'][self.tab]
        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
        assert_equal(details['Original IP'], self.src_subnet.split("/")[0])

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        tx_action = details_all['General']['Route']['Tx Action']
        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (tx_action, self.tunnel_names[0]))
        assert_equal(tx_action, self.tunnel_names[0])

    def restoreStaticRoute(self):
        self.step.genStep("Restore static route")
        self.trans_src = "{}/32".format(self.nat_ip)
        self.spsessions[0].execute("no subnet %s" % self.trans_src)
        self.spsessions[1].execute("no subnet %s" % self.dst_subnet)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgb['tgsess'].execute('killall -9 ping')

    def after(self):
        self.step.genStep('Delete nat rule on ecva.')
        applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", self.priority), self.sps[1])
