import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import paramiko
import re
import select
import ipaddress
pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_configure_outbound_DNAT_TE_871
]
class test_configure_outbound_DNAT_TE_871(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-60745: When outbound D-NAT is configured on lan interface the appliance translates the source address for 2nd
    and following outbound packets instead of destination address.
    TE-871
    Steps:
        Configure outbound D-NAT rule on ecv-a for <redacted-ip>
        Ensure that Segment Routing is disabled globally
        Add a route on tga for <redacted-ip> with next-hop as ecv-a (this is needed to send the packet to ecv-a)
        Open separate ssh sessions to ecv-a, tga, tgd(target destination after NAT)
        Enable tcpdump on ecv-a and tga over the interfaces connecting them i.e lan0 for ecv-a and eth1 for tga
        Enable tcpdump on tgd over the interface having the target destination IP
        Ping the destination <redacted-ip> from tga attached to ecv-a with count of 10
        Verify that only the 1st packet gets reply successfully  and all subsequent packets fail
        Verify on ecv-a tcpdump that all 10 pkts are received but tgd tcpdump shows only 1 pkt received
        Verify the NAT lookup for the flow in the Orchestrator as shown in the reference image
        Restore the configuration

    author: Natasha
    """

    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVA', 'AutoSFW4-ECVB']
        self.tgs = createSpecificTgInfos(['tga1', 'tgb1'], 'full')
        self.tga = self.tgs[0]  # Traffic Client B
        self.tgb = self.tgs[1]  # Traffic Server A


    def init(self):
        self.tga_lan_log = '/tmp/tg_tcpdump_tmp_log.txt'

    def addStaticRoute(self):
        pass


    def configNATPool(self, sp):
        pass

    def before(self):
        self.tgb['tgsess'].execute(('ifconfig eth1 {} netmask 255.255.255.0 up').format(self.tb_para['tgb1-eth1']))
        self.tgb['tgsess'].execute(('ip route add ' + lab_credentials.get('ip_1594') + '/24 via {} dev eth1').format(self.tb_para['ecvb-lan0-ip']))

    def test_configure_outbound_DNAT_TE_871(self):
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.interface = "lan0"
        self.direction = "outbound"
        self.src_subnet =""
        self.dst_subnet = (lab_credentials.get('ip_1988') + "/32")
        self.trans_src = ""
        self.trans_dst = (lab_credentials.get('ip_1599')) + '/32'
        self.nat_ip = (lab_credentials.get('ip_1988'))
        self.before()
        self.createTunnels()
        self.configSubnetSharing()
        self.__configRouteOnTG()
        self.configNATRule(self.sps[0])
        # Capture tagged traffic on spd lan side
        self.tgs[0]['tgsess'].execute("rm -f %s" % self.tga_lan_log)
        self.tgs[0]['tgsess'].execute("tcpdump -i eth1 icmp -n -e -c %s -w %s &" % (10, self.tga_lan_log))
        self.__pingAndVerify()
        self.verifyFlow()
        tg_log = self.tgs[0]['tgsess'].execute("tcpdump -i eth1 -n -e -r %s" % self.tga_lan_log)
        assert_true(self.parse_tcpdump_output(tg_log))

    def verify_icmp_echo_requests_and_replies(self,log_lines):
        echo_requests = 0
        echo_replies = 0

        for line in log_lines:
            if "ICMP" in line:
                if "Echo Request" in line:
                    echo_requests += 1
                elif "Echo Reply" in line:
                    echo_replies += 1

        return echo_requests == echo_replies


    def parse_tcpdump_output(self,output):
        icmp_packets = re.findall(r'ICMP echo request', output)
        icmp_replies = re.findall(r'ICMP echo reply', output)
        return len(icmp_packets), len(icmp_replies)

    def __configRouteOnTG(self):
        #self.tga["tgsess"].execute("ip route add %s/32 via %s dev eth1" % (self.dst_subnet.split('/')[0],self.tb_para['ecva-lan0-ip']))
        ip_network = ipaddress.ip_network(self.nat_ip, strict=False)
        network_address = ip_network.network_address
        self.tga["tgsess"].execute(
            "ip route add %s/24 via %s dev eth1" % (network_address, self.tb_para['ecva-lan0-ip']))

    def configureProtocals(self):
        pass

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)

    def createTunnels(self):
        spa_wan0 = self.tb_para['ecva-wan0-ip']
        spb_wan0 = self.tb_para['ecvb-wan0-ip']
        self.tunnel_names = ["a2b", "b2a"]
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create a new tunnel between appliances.')
        for i, sess in enumerate(self.spsessions):
            local_ip = spa_wan0 if i == 0 else spb_wan0
            remote_ip = spb_wan0 if i == 0 else spa_wan0
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (self.tunnel_names[i], local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % self.tunnel_names[i])

    def __pingAndVerify(self):
        fname = 'test.out'
        self.tga['tgsess'].execute('ping -c 10 %s > %s' % ((lab_credentials.get('ip_1988')), fname))
        log = self.tga['tgsess'].execute('cat %s' % fname)
        self.step.genInfo(log)
        rval = re.findall(r'0% packet loss', log)
        assert_true(rval)
        self.tga['tgsess'].execute('rm -f %s' % fname)

    def sendTraffic(self):
        pass

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        #details_all = self.getFlowDetailRest("<redacted-ip>", self.nat_ip, '0', self.sps[1])
        details_all = self.getFlowDetailRest((lab_credentials.get('ip_1595')), (lab_credentials.get('ip_1599')), '0', self.sps[0])
        details = details_all['NAT'][self.tab]
        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tgb['datapath_ip']))
        assert_equal(details['Original IP'], self.tgb['datapath_ip'])

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)


    def verify_icmp_echo_requests_and_replies(self,log_lines):
        echo_requests = 0
        echo_replies = 0

        for line in log_lines:
            if "ICMP" in line:
                if "Echo Request" in line:
                    echo_requests += 1
                elif "Echo Reply" in line:
                    echo_replies += 1

        return echo_requests == echo_replies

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
        psss

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgb['tgsess'].execute('killall -9 ping')

    def after(self):
        deleteRoutePolicies(self.spsessions[0])
        self.step.genStep('Delete nat rule on ecva.')
        applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", self.priority), self.sps[0])

