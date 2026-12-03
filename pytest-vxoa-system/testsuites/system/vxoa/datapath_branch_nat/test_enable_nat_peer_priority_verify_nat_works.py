import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from collections import OrderedDict

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_enable_nat_peer_priority_verify_nat_works,
    pytest.mark.datapath_branch_nat_mini
]
class TestEnableNatPeerPriorityVerifyNATWorks(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53391:Enable NAT with peer priority configured and verify NAT works
    author: Roxanne

    """
    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVB', 'AutoSFW4-ECVA', 'AutoSFW4-ECVC']
        self.tgs = createSpecificTgInfos(['tgb1', 'tga1', 'tgc1'], 'full')
        self.tgb = self.tgs[0]
        self.tga = self.tgs[1]
        self.tgc = self.tgs[2]

    def init(self):
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""
        self.tga_subnet = re.findall(r'.*\.', self.tga['datapath_ip'])[0] + '0/24'
        self.pl = [1, 10]
        self.expected_tunnel = ['b2a', 'b2c']
        self.count = 0
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")

    def test_enable_nat_peer_priority_verify_nat_works(self):
        # when ecvc peer-list priority is 2, ecva is 1, go tunnel b2a
        self.systemVxoaBranchNatTemp()
        # when ecvc peer-list priority is 2, ecva is 10, go tunnel b2c
        self.__configurePeerPriority(self.pl[1])
        time.sleep(15)
        self.count = 1
        self.sendTraffic()
        self.verifyFlow()

    def addSubnet(self):
        self.step.genStep("Add User route")
        self.spsessions[2].execute("subnet %s metric 50" % self.tga_subnet)

    def __configSubnetSharing(self, status='enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sps_name[sp]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sps_name[sp]))
            configLocalSubnetsSharing(sess, status)

    def configureProtocals(self):
        self.__configSystemOptimization()
        self.__configSubnetSharing('enable')
        self.addSubnet()
        self.verifyRouteLearnt(self.tga_subnet)
        self.__configurePeerPriority(self.pl[0])

    def __configurePeerPriority(self, pl):
        self.step.genStep("Configure Peer Priority on Appliance")
        self.spsessions[0].execute('system peer-list %s %s' % (self.sps_name[1], pl))
        self.spsessions[0].execute('system peer-list %s 2' % self.sps_name[2])

    def createTunnels(self):
        spb_wan0 = self.tb_para['ecvb-wan0-ip']
        spa_wan0 = self.tb_para['ecva-wan0-ip']
        spc_wan0 = self.tb_para['ecvc-wan0-ip']
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['b2a', spb_wan0, spa_wan0, 0],
            ['b2c', spb_wan0, spc_wan0, 0],
            ['a2b', spa_wan0, spb_wan0, 1],
            ['c2b', spc_wan0, spb_wan0, 2]
        ]
        # tunnels count
        self.tunnels_count = [2, 1, 1]
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        time.sleep(20)

        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sps_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active

        for num, sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[num]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sps_name[num]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count("passThrough_")
                count = count1 - count2
                self.step.genInfo("%s tunnels are created and up/active except passThrough tunnels.." % count)
                if count == exp_count:
                    break
                time.sleep(10)
            assert_equal(count, exp_count)

    def __configSystemOptimization(self, status='disable'):
        for sp,sess in enumerate(self.spsessions):
            self.step.genStep("%s 'IP Id auto optimization' and 'TCP auto optimization' on %s" % (status,self.sps_name[sp]))
            sess.execute('system auto-ipid %s' % status)
            sess.execute('system auto-syn  %s' % status)

    def __deletePeerPriority(self):
        self.step.genStep("Delete Peer Priority on Appliance")
        self.spsessions[0].execute('no system peer-list %s' % self.sps_name[1])
        self.spsessions[0].execute('no system peer-list %s' % self.sps_name[2])

    def __deleteUserSubnet(self):
        self.spsessions[2].execute("no subnet %s" % self.tga_subnet)

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.nat_ip, self.tga['datapath_ip'], '0', self.sps[0])
        details = details_all['General']['Route']
        if self.count == 0:
            expect_tunnel = self.expected_tunnel[0]
        else:
            expect_tunnel = self.expected_tunnel[1]
        self.step.genInfo(
            "Verify tunnel: Actual: %s, Expected: %s." % (details['Configured Tx Action'], expect_tunnel))
        assert_equal(details['Configured Tx Action'], expect_tunnel)

        details = details_all['NAT'][self.tab]
        self.step.genInfo(
            "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
        assert_equal(details['Original IP'], self.src_subnet.split("/")[0])

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

    def after(self):
        self.__configSystemOptimization('enable')
        self.__deletePeerPriority()
        self.__deleteUserSubnet()