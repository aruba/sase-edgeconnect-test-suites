import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_configure_overlapping_subnets_with_dnat
]
class TestConfigureOverlappingSubnetsWithDNAT(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53351: Configure the overlapping subnets with d-nat and verify the behavior
    Steps:
    tga2 and tgb2 must have same datapath IP(overlapping ip)
    ecva-wan1 and ecvb-wan1 must have same ip(overlapping ip)
    1. Configure GRE tunnel between ecva and ecvb
    2. Disable subnet sharing on both(ecva, ecvb)
    3. Add static route
        subnet <redacted-ip>/32 on ecvb
    4. configure outbound(l2w) nat rule on ecvb
       prio     intf    dir         Proto   src sub             dst sub         trans src
       10       lan1    Outbound    Any     <redacted-ip>/32     <redacted-ip>/32   <redacted-ip>/32
    5. add static route on ecva
        subnet <redacted-ip>/32 segment Default nexthop <redacted-ip> interface wan0 metric 52
    6. Configure Route policy on ECVB with traffic matching src IP takes b2a tunnel
        route-map map1 10 match matchstr either_ip:<redacted-ip>/32
    7. Add a static route without next hop and interface and advertise it to Ecorg Peers
        subnet <redacted-ip>/32 segment Default nexthop <redacted-ip> interface lan1
    8. configure inbound(w2l) nat rule on ecva
       prio     intf    dir         Proto   dst sub         trans dst
       10       any     Inbound     any     <redacted-ip>/32   <redacted-ip>/32
    9. Verify the NAT rule using tunbug nf9 on ecva and ecvb
    10. Send ping traffic to <redacted-ip> from tgb2
    11. Verify flow using tunbug command,(tunbug 722 then tunbug 723)
    12. Verify flow details(src: <redacted-ip>, dst: <redacted-ip>, port: 0) on ecvb
       Verify Src NAT translation details on ecvb.
        LAN SNAT
            NAT type            source-nat
            NAT direction       outbound
            NAT IP              <redacted-ip>
            Original IP         <redacted-ip>
            Ingress interface   4
            Priority            10
    13. Verify flow details(src: <redacted-ip>, dst: <redacted-ip>, port: 0) on ecva
       Verify Dst NAT translation details on ecva.
        LAN DNAT
            NAT type            dest-nat
            NAT direction       inbound
            NAT IP              <redacted-ip>
            Original IP         <redacted-ip>
            NAT Port            7238
            Original Port       7238
            Priority            10
    14. Verify other flow details
    15. Restore the configuration

    author: Roxanne
    """

    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVB', 'AutoSFW4-ECVA']
        self.tgs = createSpecificTgInfos(['tgb2', 'tga2'], 'full')
        self.tgb = self.tgs[0]  # Traffic Client B
        self.tga = self.tgs[1]  # Traffic Server A

    def init(self):
        self.src_subnet = self.tga['datapath_ip'] + '/32'  # tgb-eth1 should be <redacted-ip>, same as tga-eth1
        self.dst_subnet = (lab_credentials.get('ip_2907') + "/32")
        self.trans_src = (lab_credentials.get('ip_2911') + "/32")
        self.trans_dst = ""
        self.nat_ip = (lab_credentials.get('ip_2907'))
        ip = self.tga['datapath_ip'].split('.')
        ip[3] = '0'
        self.src_subnet_mask = '.'.join(ip) + '/32'

    def configNATPool(self, sp):
        pass

    def before(self):
        self.tgb['tgsess'].execute(('ifconfig eth1 {} netmask 255.255.255.0 up').format(self.tb_para['tga2-eth1']))
        self.tgb['tgsess'].execute(('ip route add 0.0.0.0/0 via {} dev eth1').format(self.tb_para['ecva-lan1-ip']))

    def test_configure_overlapping_subnets_with_dnat(self):
        self.interface = "lan1"
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.direction = "inbound"
        self.interface = "any"
        self.src_subnet = ""
        #self.dst_subnet = "<redacted-ip>/32"
        self.dst_subnet = (lab_credentials.get('ip_2907') + "/32")
        self.trans_src = ""
        self.trans_dst = self.tga['datapath_ip'] + '/32'
        #self.spsessions[1].execute("subnet %s %s" % (self.dst_subnet, self.advertize))
        self.spsessions[1].execute("subnet %s segment Default nexthop %s interface wan0 metric 52 %s" % (self.dst_subnet, self.tb_para['wanem1-eth1'], self.advertize))
        self.step.genStep("Configure Route policy on ECVB with traffic matching src IP takes b2a tunnel")
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute('route-map map1 10 match matchstr either_ip:%s' % self.src_subnet_mask)
        self.spsessions[0].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnel_names[0])
        time.sleep(3)

        self.step.genStep("Add a static route without next hop and interface and advertise it to Ecorg Peers")
        self.spsessions[1].execute("subnet %s segment Default nexthop %s interface lan1 %s" % (self.dst_subnet, self.tb_para['tga2-eth1'], self.advertize))
        time.sleep(10)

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
        #assert_true(self.verifyFlowsCount(0, "<redacted-ip>", self.nat_ip))
        assert_true(self.verifyFlowsCount(0, (lab_credentials.get('ip_2911')), self.nat_ip))
        self.step.genStep("Send ping traffic from tgb2 to tga2.")
        self.tgb['tgsess'].execute('nohup ping %s &' % self.nat_ip)
        time.sleep(60)

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        #details_all = self.getFlowDetailRest("<redacted-ip>", self.nat_ip, '0', self.sps[1])
        details_all = self.getFlowDetailRest((lab_credentials.get('ip_2911')), self.nat_ip, '0', self.sps[1])
        details = details_all['NAT'][self.tab]
        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tga['datapath_ip']))
        assert_equal(details['Original IP'], self.tga['datapath_ip'])

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        #tx_action = details_all['General']['Route']['Tx Action']
        #self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (tx_action, self.tunnel_names[1]))
        #assert_equal(tx_action, self.tunnel_names[1])

    def checkNatTranslationByTunbug(self):
        self.spsessions[1].execute("tunbug 722")
        for i in range(10):
            response = self.spsessions[1].execute("tunbug 723")
            ret = re.findall(r'LAN NAT  :(.*)', response)
            if len(ret) > 0:
                ret = ret[0]
                actual_nat_ip = re.findall(r'\(NAT-IP:NAT-Port\)(\S+):', ret)[0]
                self.direction = "inbound"
                self.nat_type = "dest-nat"
                if self.direction not in ret:
                    continue
                assert_true(self.direction in ret)
                assert_true(self.nat_type in ret)
                assert_true(actual_nat_ip in self.nat_ip)
                self.nat_ip = actual_nat_ip
            else:
                time.sleep(5)
                continue

    def restoreStaticRoute(self):
        self.step.genStep("Restore static route")
        #self.trans_src = "<redacted-ip>/32"
        self.trans_src = (lab_credentials.get('ip_2911') + "/32")
        self.spsessions[0].execute("no subnet %s" % self.trans_src)
        self.spsessions[1].execute("no subnet %s" % self.dst_subnet)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgb['tgsess'].execute('killall -9 ping')

    def after(self):
        deleteRoutePolicies(self.spsessions[0])
        self.step.genStep('Delete nat rule on ecva.')
        applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", self.priority), self.sps[1])
        self.step.genStep("Restore static route")
        self.spsessions[1].execute("no subnet {} segment Default nexthop {} interface wan0".format(self.dst_subnet, self.tb_para['wanem1-eth1']))
        self.spsessions[1].execute("no subnet {} segment Default nexthop {} interface lan1".format(self.dst_subnet, self.tb_para['tga2-eth1']))
