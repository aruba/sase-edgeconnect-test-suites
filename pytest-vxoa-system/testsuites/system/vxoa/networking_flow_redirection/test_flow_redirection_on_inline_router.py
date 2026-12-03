import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import random
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection,
    pytest.mark.flow_redirection_sk,
    pytest.mark.TestFlowRedirectionOnInlineRouter
]
class TestFlowRedirectionOnInlineRouter(TestCase):
    """
    vxoa-3782:Flow Redirection on Inline Router Mode

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # VXs
        self.sp_name = ['sk-vxc1', 'sk-vxc2', 'sk-vxb1']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs_name = ['sk-tgb4', 'sk-tgc4']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # mgmt1
        self.spc_mgmt1 = self.tb_para['vxc1-mgmt1-ip']
        self.spg_mgmt1 = self.tb_para['vxc2-mgmt1-ip']
        # wan0
        self.spc_wan0 = self.tb_para['vxc1-wan0-ip']
        self.spg_wan0 = self.tb_para['vxc2-wan0-ip']
        # lan0
        self.spc_lan0 = self.tb_para['vxc1-lan0-ip']
        self.spg_lan0 = self.tb_para['vxc2-lan0-ip']
        # wan1
        self.spc_wan1 = self.tb_para['vxc1-wan1-ip']
        self.spg_wan1 = self.tb_para['vxc2-wan1-ip']
        # lan1
        self.spc_lan1 = self.tb_para['vxc1-lan1-ip']
        self.spg_lan1 = self.tb_para['vxc2-lan1-ip']
        # bvi0
        self.spb_bvi0 = self.tb_para['vxb1-bvi0-ip']
        # Tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['c2b', self.spc_wan0, self.spb_bvi0, 0],
            ['g2b', self.spg_wan0, self.spb_bvi0, 1],
            ['b2c', self.spb_bvi0, self.spc_wan0, 2],
            ['b2g', self.spb_bvi0, self.spg_wan0, 2]
        ]
        # verify tunnels
        self.exp_tn = [1,1,2]
        # Route Policies
        self.routeMaps = [
            # [Priority, Match Cirteria IP Source, Match Cirteria IP Dest, Destination, Fallback, Appliance]
            [10, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip'], 'tunnel g2b', 'pass-through', 1],
            [10, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], 'tunnel b2g', 'pass-through', 2],
        ]
        # sk-VR17 G1 and G2
        self.vr17_g1 = self.tb_para['VR17-G1']
        self.vr17_g2 = self.tb_para['VR17-G2']
        self.ports = ["2153"]
        # flows
        self.flowscli = FlowsCli()

        self.beyond821 = compareApplianceVersion(self.spsessions[0], '8.2.1')
        if self.beyond821:
            self.advertize = ""
        else:
            self.advertize = "advertize enable"

        # vxoa version
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        # Flow Redirection on interfaces:
        # mgmt1/wan0/lan0/wan1/lan1/bvi0/bvi1 or any other datapath interface like blan0, bwan0, tlan0, twan0, etc
        # Only mgmt1 can be used as cluster interfaces on 8.0 and below
        # mgmt1/wan0/lan0/wan1/lan1/bvi0/bvi1 can be used as cluster interfaces on 8.1.x and above
        # TODO: VXOA - 39652, We can reopen VXOA-22548(fixed in <redacted-ip>) and port fixes if needed for 8.1.5
        # if 0 < self.vxoa_version < 810:
        if 0 < self.vxoa_version <= 816:
            self.flowRedirections = {
                'mgmt1': [self.spg_mgmt1, self.spc_mgmt1]
            }
        else:
            self.flowRedirections = {
                'mgmt1': [self.spg_mgmt1, self.spc_mgmt1],
                'wan0': [self.spg_wan0, self.spc_wan0, self.tb_para['VR14-G2'], self.tb_para['VR14-G4']],
                'wan1': [self.spg_wan1, self.spc_wan1, self.tb_para['VR15-G2'], self.tb_para['VR15-G4']],
                'lan0': [self.spg_lan0, self.spc_lan0, self.tb_para['VR17-G1'], self.tb_para['VR17-G2']],
                'lan1': [self.spg_lan1, self.spc_lan1, self.tb_para['VR18-G1'], self.tb_para['VR18-G2']],
            }

    def __systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
            sess.execute("write memory")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def __configTunnels(self):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active
        for i,sess in enumerate(self.spsessions):
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (self.exp_tn[i], self.sp_name[i]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count("passThrough_")
                count = count1 - count2
                self.step.genInfo("%s tunnels are created and up/active except passThrough tunnels.." % count)
                if count == self.exp_tn[i]:
                    break
                time.sleep(10)
            assert_equal(count, self.exp_tn[i])

    def __configRoutePolicies(self):
        for num,sess in enumerate(self.spsessions):
            self.step.genStep('Delete all Route Policies on %s.' % self.sp_name[num])
            deleteRoutePolicies(sess)
            sp_version = getApplianceVersion(sess)
            self.step.genStep('Get %s version: %s' % (self.sp_name[num], sp_version))
            self.step.genStep('Add new Route Policies on %s.' % self.sp_name[num])
            for rp in self.routeMaps:
                if rp[-1] == num:
                    route_idx = 'route-map map1 %s ' % rp[0]
                    scr_ip = re.findall(r'.*\.', rp[1])[0] + '0/24'
                    dst_ip = re.findall(r'.*\.', rp[2])[0] + '0/24'
                    if sp_version == '8.0':
                        route_mat = "match protocol ip %s %s app any dscp any vlan any" % (scr_ip, dst_ip)
                    else:
                        route_mat = "match matchstr src_ip:%s,dst_ip:%s" % (scr_ip, dst_ip)
                    route_dst = 'set %s ' % rp[3]
                    route_fb = "if-down %s" % rp[4] if rp[3] else ""
                    sess.execute(route_idx + 'comment ""')
                    sess.execute(route_idx + route_mat)
                    sess.execute(route_idx + route_dst + route_fb)
                    sess.execute('show route-map map1')

    def __configFlowRedirection(self, sp, interface):
        self.__clearOldClusterPeer(sp)
        self.__clearClusterSubnet(sp)
        self.step.genStep("Enable Flow Redirection on %s on %s" % (interface, self.sp_name[sp]))
        self.spsessions[sp].execute('cluster interface %s' % interface)
        self.spsessions[sp].execute('cluster peer %s' % self.flowRedirections[interface][sp])
        if interface == 'mgmt1':
            self.spsessions[sp].execute('no interface %s shutdown' % interface, timeout=15)
            self.spsessions[sp].execute('y', timeout=15)
        else:
            self.__configClusterSubnet(sp, interface)
        self.spsessions[sp].execute('flow-redirection enable')

    def __configClusterSubnet(self, sp, interface):
        self.step.genStep("Config subnet and nexthop for cluster interface, or cluster peer will be Unreachable")
        cluster_sn = self.flowRedirections[interface][sp]
        cluster_nh = self.flowRedirections[interface][sp-2]
        if 0 < self.vxoa_version <= 816:
            self.spsessions[sp].execute('subnet %s/32 %s' % (cluster_sn, self.advertize))
            self.spsessions[sp].execute('ip datapath route %s /32 %s metric 50' % (cluster_sn,cluster_nh))
        else:
            self.spsessions[sp].execute('subnet %s/32 %s' % (cluster_sn, self.advertize))
            self.spsessions[sp].execute('subnet %s/32 nexthop %s' % (cluster_sn,cluster_nh))
            self.spsessions[sp].execute('subnet %s/32 nexthop %s dir any' % (cluster_sn,cluster_nh))

    def __clearClusterSubnet(self, sp, except_if='mgmt1'):
        for interface in self.flowRedirections:
            if interface != except_if:
                self.step.genStep("Clear up added subnet for cluster")
                cluster_sn = self.flowRedirections[interface][sp]
                cluster_nh = self.flowRedirections[interface][sp-2]
                if 0 < self.vxoa_version <= 816:
                    self.spsessions[sp].execute('no subnet %s/32' % cluster_sn)
                    self.spsessions[sp].execute('no ip datapath route %s /32 %s' % (cluster_sn,cluster_nh))
                else:
                    self.spsessions[sp].execute('no subnet %s/32' % cluster_sn)
                    self.spsessions[sp].execute('no subnet %s/32 nexthop %s' % (cluster_sn,cluster_nh))

    def __clearOldClusterPeer(self, sp):
        self.step.genStep("Clear old cluster peer on %s" % self.sp_name[sp])
        for fr in self.flowRedirections:
            self.spsessions[sp].execute('no cluster peer %s' % self.flowRedirections[fr][sp])

    def __verifyClusterState(self, sp, interface, loops=10, interval=10):
        self.step.genStep("Verify Cluster State on %s" % self.sp_name[sp])
        cluster_if = ''
        cluster_ok = 0
        # Wait untill the peer state is OK
        for i in range(loops):
            response = self.spsessions[sp].execute('show cluster')
            cluster_if = re.findall(r'Cluster interface:\s*(\w+)', response, re.M)[0]
            cluster_ok = response.count('OK')
            if cluster_ok >= 1:
                break
            time.sleep(interval)
        assert_equal(cluster_if, interface)
        assert_true(cluster_ok >= 1)

    def __sendFlow(self):
        # Stop old traffic
        self.step.genStep("Abort current traffic")
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        # Sleep 15 seconds
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        # Verify no tcpperf flow exist
        self.step.genInfo("Reset active flow and verify no tcpperf flow exist.")
        self.spsessions[0].execute('active-flows reset-all')
        self.spsessions[1].execute('active-flows reset-all')
        assert_true(self.flowscli.verifyFlowsCount(self.spsessions[0], expected=0, ports=self.ports))
        assert_true(self.flowscli.verifyFlowsCount(self.spsessions[1], expected=0, ports=self.ports))
        # Send new traffic
        self.step.genStep('Send traffic from %s to %s with tcpperf' % (self.tgs_name[0], self.tgs_name[1]))
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports)
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

    def __verifyFlowRedirection(self, sp, from_to, expected_flow):
        fr_str = 'To Owner' if from_to ==1 else 'From Peer'
        self.step.genStep("Verify Flow Redirection %s on %s" % (fr_str, self.sp_name[sp]))
        output = self.spsessions[sp].execute('show flow-redirection')
        fr_num = int(re.findall(r'TOTAL:\s*(\w+)', output, re.M)[from_to])
        self.step.genStep("TOTAL Flows of Flow Redirection: %s" % fr_num)
        assert_true(fr_num >= expected_flow)

    def __configHairPin(self, sp, status='enable'):
        beyond_8173 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0333')))
        self.step.genInfo("beyond_8173: %s" % beyond_8173)
        if beyond_8173:
            self.step.genStep(("Hair-pin option is not available since " + lab_credentials.get('ip_0333') + "+, Internal hairpin is now ALWAYS ON."))
        else:
            self.step.genStep("%s hair-pinning on %s" % (status, self.sp_name[sp]))
            self.spsessions[sp].execute("system int-hairpin %s" % status)

    def __setHubAppliance(self, sp):
        if sp >= 0:
            # set given sp as hub and advertising 0.0.0.0/0
            self.step.genStep(("set %s as hub and advertising 0.0.0.0/0") % self.sp_name[sp])
            self.spsessions[sp].execute(('subnet 0.0.0.0/0 %s') % self.advertize)
            # NEED TO REMOVE IF EXIST lan side route(bug 33036):
            # sk-vxc1: ip datapath route 0.0.0.0 /0 <redacted-ip> metric 10
            # sk-vxc2: ip datapath route 0.0.0.0 /0 <redacted-ip> metric 10
            if 0 < self.vxoa_version <= 816:
                if sp == 0:
                    self.spsessions[sp].execute(('no ip datapath route 0.0.0.0 /0 %s') % self.vr17_g1)
                if sp == 1:
                    self.spsessions[sp].execute(('no ip datapath route 0.0.0.0 /0 %s') % self.vr17_g2)
        else:
            # remove subnects 0.0.0.0/0 from all appliances
            self.step.genStep(("Remove subnects 0.0.0.0/0 from all appliances"))
            for sess in self.spsessions:
                sess.execute(('no subnet 0.0.0.0/0'))

    def __configSubnetSharing(self, status='enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_name[sp]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_name[sp]))
            configLocalSubnetsSharing(sess, status)

    def test_FlowRedirectionOnInlineRouter(self):
        # Hair-pin Traffic
        self.__configHairPin(0, 'enable')
        self.__configHairPin(1, 'enable')
        self.__configHairPin(2, 'disable')
        # Set Hub
        self.__setHubAppliance(0)
        self.__setHubAppliance(1)
        # Enable Subnet Sharing
        self.__configSubnetSharing('enable')
        # Config subnet and nexthop
        if 0 < self.vxoa_version <= 816:
            # Add subnet for sk-tgb4
            self.step.genStep("Add subnet for sk-tgb4")
            src_tg_subnet = re.findall(r'.*\.', self.tb_para["tgb4-eth1"])[0] + '0/24'
            self.spsessions[2].execute('subnet %s advertize enable' % src_tg_subnet)
            # Add Lan side route on sk-vxb1 for sk-tgb4
            self.step.genStep("Add Lan side route on sk-vxb1 for sk-tgb4")
            self.spsessions[2].execute(('ip datapath route 0.0.0.0 /0 %s metric 10') % self.tb_para['VR11-G1'])
            # Add subnet for sk-tgc4
            self.step.genStep("Add subnet for sk-tgc4")
            dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0/24'
            self.spsessions[0].execute('subnet %s %s' % (dst_tg_subnet, self.advertize))
            self.spsessions[1].execute('subnet %s %s' % (dst_tg_subnet, self.advertize))
            # Add Lan side route on sk-vxc1 and sk-vxc2 for sk-tgc4
            self.step.genStep("Add Lan side route on sk-vxc1 and sk-vxc2 for sk-tgc4")
            dst_tg_dp = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0 /24'
            self.spsessions[0].execute('ip datapath route %s %s metric 10' % (dst_tg_dp, self.tb_para['VR17-G1']))
            self.spsessions[1].execute('ip datapath route %s %s metric 10' % (dst_tg_dp, self.tb_para['VR17-G2']))
        else:
            self.step.genStep("Add subnet for tg")
            src_tg_subnet = re.findall(r'.*\.', self.tb_para["tgb4-eth1"])[0] + '0/24'
            self.spsessions[2].execute('subnet %s %s' % (src_tg_subnet, self.advertize))
            self.spsessions[2].execute('subnet %s nexthop %s' % (src_tg_subnet, self.tb_para['VR11-G1']))
            self.spsessions[2].execute('subnet %s nexthop %s dir from-wan' % (src_tg_subnet, self.tb_para['VR11-G1']))
            dst_tg_subnet = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0/24'
            self.spsessions[0].execute('subnet %s %s' % (dst_tg_subnet, self.advertize))
            self.spsessions[0].execute('subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR17-G1']))
            self.spsessions[0].execute('subnet %s nexthop %s dir from-wan' % (dst_tg_subnet, self.tb_para['VR17-G1']))
            self.spsessions[1].execute('subnet %s %s' % (dst_tg_subnet, self.advertize))
            self.spsessions[1].execute('subnet %s nexthop %s' % (dst_tg_subnet, self.tb_para['VR17-G2']))
            self.spsessions[1].execute('subnet %s nexthop %s dir from-wan' % (dst_tg_subnet, self.tb_para['VR17-G2']))
        # Config Tunnels
        self.__configTunnels()
        # Config Route Policies
        self.__configRoutePolicies()
        self.step.genStep("Config PBR on sk-VR17 G3 next-hop to sk-vxc1 wan0, It's done.")
        # Test Flow Redirection on different interfaces
        sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        for interface in self.flowRedirections:
            self.step.genStep("Test Flow Redirection on interface: %s" % interface)
            # Config Flow Redirection
            self.__configFlowRedirection(0, interface)
            self.__configFlowRedirection(1, interface)
            # We may need to wait a few seconds before the peer state is OK
            self.step.genStep("Sleep 30 seconds")
            time.sleep(30)
            # Verify Cluster State
            self.__verifyClusterState(0, interface)
            self.__verifyClusterState(1, interface)
            # Erase network memory
            self.__systemNetworkMemoryErase()
            # Send Traffic
            self.step.genStep("Launch traffic and ensure redirected to the attached appliance(s) accordingly.")
            self.__sendFlow()
            # Verify Flow Redirection
            self.__verifyFlowRedirection(0, 1, 1)
            self.__verifyFlowRedirection(1, 0, 1)
            # Sleep 5 seconds
            self.step.genStep("Sleep 5 seconds")
            time.sleep(5)
        
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.__configHairPin(0, 'disable')
            self.__configHairPin(1, 'disable')
            self.__setHubAppliance(-1)
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
            deleteTunnel(self.spsessions)
            self.__clearOldClusterPeer(0)
            self.__clearOldClusterPeer(1)
            if 0 < self.vxoa_version <= 816:
                # Add Lan side route on sk-vxb1 for sk-tgb4
                self.step.genStep("Remove Lan side route on sk-vxb1 for sk-tgb4")
                self.spsessions[2].execute(('no ip datapath route 0.0.0.0 /0 %s') % self.tb_para['VR11-G1'])
                self.step.genStep("Remove Lan side route on sk-vxc1 and sk-vxc2 for sk-tgc4")
                dst_tg_dp = re.findall(r'.*\.', self.tb_para["tgc4-eth1"])[0] + '0 /24'
                self.spsessions[0].execute('no ip datapath route %s %s' % (dst_tg_dp, self.tb_para['VR17-G1']))
                self.spsessions[1].execute('no ip datapath route %s %s' % (dst_tg_dp, self.tb_para['VR17-G2']))
            else:
                self.__clearClusterSubnet(0)
                self.__clearClusterSubnet(1)
            for sess in self.spsessions:
                sess.execute('cluster interface mgmt1')
                sess.execute('flow-redirection disable')
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)