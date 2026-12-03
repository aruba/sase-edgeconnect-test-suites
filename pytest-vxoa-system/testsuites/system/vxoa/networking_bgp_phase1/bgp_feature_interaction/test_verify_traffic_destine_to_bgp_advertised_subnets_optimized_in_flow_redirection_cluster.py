import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_feature_interaction,
    pytest.mark.TestVerifyTrafficDestineToBGPAdvertisedSubnetOptimizedInFlowRedirection
]
class TestVerifyTrafficDestineToBGPAdvertisedSubnetOptimizedInFlowRedirection(TestCase):
    """
    vxoa-4497:verify_traffic_destine_to_bgp_advertised_subnets_optimized_in_flow_redirection_cluster

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV','Site2-ECV','Site2-ECV2']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR3-DC','VR8-Site2']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # TGs
        self.tgs_name = ['dc-tg3', 'site2-tg1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.s2_mgmt1 = self.tb_params['site2-ecv-mgmt1-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.s2_lan0 = self.tb_params['site2-ecv-lan0-ip']
        self.e2_mgmt1 = self.tb_params['site2-ecv2-mgmt1-ip']
        self.e2_wan0 = self.tb_params['site2-ecv2-wan0-ip']
        self.e2_lan0 = self.tb_params['site2-ecv2-lan0-ip']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr3_g2 = self.tb_params['VR3-G2']
        self.vr8_g1 = self.tb_params['VR8-G1']
        self.vr8_g3 = self.tb_params['VR8-G3']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.dc_bgp_enable = 'enable'
        self.dc_bgp_asn = 100
        self.dc_bgp_router_ip = self.dc_wan0
        self.dc_bgp_redistribute = 'enable'
        # BGP config on Site2-ECV
        self.s2_bgp_enable = 'enable'
        self.s2_bgp_asn = 200
        self.s2_bgp_router_ip = self.s2_wan0
        self.s2_bgp_redistribute = 'enable'
        # BGP config on Site2-ECV2
        self.e2_bgp_enable = 'enable'
        self.e2_bgp_asn = 201
        self.e2_bgp_router_ip = self.e2_wan0
        self.e2_bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config = [
            [self.dc_bgp_enable, self.dc_bgp_asn, self.dc_bgp_router_ip, self.dc_bgp_redistribute],
            [self.s2_bgp_enable, self.s2_bgp_asn, self.s2_bgp_router_ip, self.s2_bgp_redistribute],
            [self.e2_bgp_enable, self.e2_bgp_asn, self.e2_bgp_router_ip, self.e2_bgp_redistribute]
        ]
        # BGP Branch peer on DC-ECV lan0
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'Branch'
        # nbr export map refer to bug 32700
        self.vr3_export = int('7f', 16)
        self.vr3_pwd = genRandomChar("alphabet", 8)

        # BGP Branch peer on Site2-EVC lan0
        self.vr8_ip = self.vr8_g1
        self.vr8_asn = 2002
        self.vr8_import = 'enable'
        self.vr8_metric = 0
        self.vr8_type = 'Branch'
        # nbr export map refer to bug 32700
        self.vr8_export = int('7f', 16)
        self.vr8_pwd = genRandomChar("alphabet", 8)

        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr3_ip, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.vr3_pwd]
        ]
        self.bgp_nbr_on_s2_ecv = [
            [self.vr8_ip, self.vr8_asn, self.vr8_import, self.vr8_metric, self.vr8_type, self.vr8_export, self.vr8_pwd]
        ]
        self.bgp_nbr_on_s2_ecv2 = [
            [self.vr8_ip, self.vr8_asn, self.vr8_import, self.vr8_metric, self.vr8_type, self.vr8_export, self.vr8_pwd]
        ]

        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [
            [self.vr3_asn, self.dc_lan0, self.dc_bgp_asn, self.vr3_pwd, self.vr_bgp_redistribute],
            [self.vr8_asn, self.s2_lan0, self.s2_bgp_asn, self.vr8_pwd, self.vr_bgp_redistribute]
        ]
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # Create tunnel between DC-ECV and Site2-ECV and Site2-ECV2
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            ['dc_e2', self.dc_wan0, self.e2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.dc_wan0, 1],
            ['e2_dc', self.e2_wan0, self.dc_wan0, 2]
        ]
        # Verify tunnels count
        self.exp_tn = [2, 1, 1]
        # Route Policies
        self.routeMaps = [
            # [Priority, Match Cirteria IP Source, Match Cirteria IP Dest, Destination, Fallback, Appliance]
            [10, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], 'tunnel dc_e2', 'pass-through', 0],
            [10, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip'], 'tunnel e2_dc', 'pass-through', 2],
        ]
        # Cluster Interfaces
        self.flowRedirections = {
            'mgmt1': ['OK', self.e2_mgmt1, self.s2_mgmt1]
        }
        self.ports = ["2153"]
        # flows
        self.flowscli = FlowsCli()
        # vxoa version
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "first_3d_int")

    def __configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Enable 'Use shared subnet information' on %s" % self.sp_name[num])
            configSubnetsSharing(sess, status)
            configLocalSubnetsSharing(sess, status)

    def __configTunnels(self):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    #sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active
        for i,sess in enumerate(self.spsessions):
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (self.exp_tn[i], self.sp_name[i]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                response = response.split('----\r\n')[1]
                man_tunnel = []
                for k in response.split('\n'):
                    if not 'passThrough' in k:
                        man_tunnel.append(k)
                count = str(man_tunnel).count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == self.exp_tn[i]:
                    break
                time.sleep(10)
            assert_equal(int(count), self.exp_tn[i])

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
        self.step.genStep("Enable Flow Redirection on %s on %s" % (interface, self.sp_name[sp]))
        self.spsessions[sp].execute('cluster interface %s' % interface)
        self.spsessions[sp].execute('cluster peer %s' % self.flowRedirections[interface][sp])
        self.spsessions[sp].execute('no interface %s shutdown' % interface, timeout=15)
        self.spsessions[sp].execute('y')
        self.spsessions[sp].execute('flow-redirection enable')

    def __clearOldClusterPeer(self, sp):
        self.step.genStep("Clear old cluster peer on %s" % self.sp_name[sp])
        for fr in self.flowRedirections:
            self.spsessions[sp].execute('no cluster peer %s' % self.flowRedirections[fr][sp])

    def __verifyClusterState(self, sp, interface, loops=10, interval=10):
        self.step.genStep("Verify Cluster State on %s" % self.sp_name[sp])
        cluster_if = ''
        cluster_ok = ''
        # Wait until the peer state is OK
        for i in range(loops):
            output = self.spsessions[sp].execute('show cluster')
            cluster_if = re.findall(r'Cluster interface:\s*(\w+)', output, re.M)[0]
            rows = output.split('\r\n')
            for row in rows:
                if row.startswith(self.flowRedirections[interface][sp]):
                    cluster_ok = row.split()[1]
                    break
            if cluster_ok == self.flowRedirections[interface][0]:
                break
            time.sleep(interval)
        assert_equal(cluster_if, interface)
        assert_equal(cluster_ok, self.flowRedirections[interface][0])

    def __sendFlowAndVerify(self):
        # Tried a few times cause tunnel flapping cause no flow
        fr_t = 0
        fr_f = 0
        for seq in range(1, 20):
            self.step.genStep("Test Loop: %d/20" % seq)

            self.step.genStep("Abort current traffic verify no tcpperf flow exist.")
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])

            self.spsessions[0].execute('active-flows reset-all')
            self.spsessions[1].execute('active-flows reset-all')
            self.spsessions[2].execute('active-flows reset-all')

            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])

            self.step.genStep('Send traffic from %s to %s with tcpperf' % (self.tgs_name[0], self.tgs_name[1]))
            # after testbed moved, tg upgraded to fc28 and no tcpperf, use iperf instead.
            # sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], ports=self.ports, bw=5000)
            sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ports=self.ports, protocol='tcp', bw='5M', duration=3600)
            time.sleep(10)

            self.step.genStep("Verify %s should have one tcp flow on port %s" % (self.sp_name[2], self.ports))
            flows = self.flowscli.getFlows(self.spsessions[2], ports=self.ports)
            if len(flows["Flows"]) >= 1:
                self.step.genStep("Get Flow Redirection")
                fr_t = self.__getFlowRedirection(1, 1)
                fr_f = self.__getFlowRedirection(2, 0)

            self.step.genStep("Check if exist flow redirection or not")
            if (fr_t == 1) and (fr_f == 1):
                break

            self.step.genStep("Sleep 10 seconds and try once again")
            time.sleep(10)

        # Verify flow-redirection
        self.step.genStep("Verify Flow Redirection should be From: %s, To: %s" % (fr_t, fr_f))
        assert_true(fr_t >= 1)
        assert_true(fr_f >= 1)

    def __getFlowRedirection(self, sp, from_to):
        fr_str = 'To Owner' if from_to ==1 else 'From Peer'
        self.step.genInfo("Verify Flow Redirection %s on %s" % (fr_str, self.sp_name[sp]))
        output = self.spsessions[sp].execute('show flow-redirection')
        fr_num = int(re.findall(r'TOTAL:\s*(\w+)', output, re.M)[from_to])
        self.step.genInfo("TOTAL Flows of Flow Redirection: %s" % fr_num)
        return fr_num

    def __configHairPin(self, sp, status='enable'):
        self.step.genStep("%s hair-pinning on %s" % (status, self.sp_name[sp]))
        self.spsessions[sp].execute("system int-hairpin %s" % status)

    def __setHubAppliance(self, sp):
        if sp >= 0:
            # set given sp as hub and advertising 0.0.0.0/0
            self.step.genStep(("set %s as hub and advertising 0.0.0.0/0") % self.sp_name[sp])
            self.spsessions[sp].execute(('subnet 0.0.0.0/0 advertize enable'))
        else:
            # remove subnects 0.0.0.0/0 from all appliances
            self.step.genStep(("Remove subnects 0.0.0.0/0 from all appliances"))
            for sess in self.spsessions:
                sess.execute(('no subnet 0.0.0.0/0'))

    def __systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")

    def test_VerifyTrafficDestineToBGPAdvertisedSubnetOptimizedInFlowRedirection(self):
        self.step.genStep("Enable Hair-pin Traffic")
        self.__configHairPin(0, 'disable')
        self.__configHairPin(1, 'enable')
        self.__configHairPin(2, 'enable')

        self.step.genStep(("Remove Advertising 0.0.0.0/0"))
        self.__setHubAppliance(-1)

        self.step.genStep("Enable Subnet Sharing")
        self.__configSubnetSharing('enable')
        self.step.genStep("Enable Boost")
        for sp in self.spsessions:
            sp.execute("config terminal")
            sp.execute("system eclicense boost bandwidth 50000")
            sp.execute("system eclicense boost enable")

        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

        self.step.genStep("Configure BGP neighbor for Site2-ECV2 on VR8")
        self.vrs[1]['vr_sess'].execute("")
        self.vrs[1]['vr_sess'].execute("conf t")
        self.vrs[1]['vr_sess'].execute("no service password-encryption")
        self.vrs[1]['vr_sess'].execute("router bgp %s" % self.vr8_asn)
        self.vrs[1]['vr_sess'].execute("neighbor %s remote-as %s" % (self.e2_lan0, self.e2_bgp_asn))
        self.vrs[1]['vr_sess'].execute("neighbor %s password %s" % (self.e2_lan0, self.vr8_pwd))
        self.vrs[1]['vr_sess'].execute("end")
        time.sleep(15)
        getVRBGP(self.vrs[1]['vr_sess'], self.vr8_asn, 'full')

        self.step.genStep("Configure BGP Branch on wan1 on DC-ECV")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

        self.step.genStep("Configure BGP Branch on lan0 on Site2-ECV")
        self.BGPCli.configBGP(1, self.spsessions[1], self.bgp_config[1], self.bgp_nbr_on_s2_ecv)

        self.step.genStep("Configure BGP Branch on lan0 on Site2-ECV2")
        self.BGPCli.configBGP(2, self.spsessions[2], self.bgp_config[2], self.bgp_nbr_on_s2_ecv2)

        for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

        for num, nbr in enumerate(self.bgp_nbr_on_s2_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[1], nbr[0], self.expected_state)
            assert_true(ret)

        for num, nbr in enumerate(self.bgp_nbr_on_s2_ecv2):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[2], nbr[0], self.expected_state)
            assert_true(ret)

        # We do not need to add subnet for TGs, they should be from bgp advertised.
        # self.step.genStep("Add subnet for dc-tg3")
        # src_tg_subnet = re.findall(r'.*\.', self.tb_params["dc-tg3-eth1"])[0] + '0/24'
        # self.spsessions[0].execute('subnet %s advertize enable' % src_tg_subnet)
        # self.step.genStep("Add subnet for site2-tg1")
        # dst_tg_subnet = re.findall(r'.*\.', self.tb_params["site2-tg1-eth1"])[0] + '0/24'
        # self.spsessions[0].execute('no subnet %s' % dst_tg_subnet)
        # self.spsessions[1].execute('no subnet %s' % dst_tg_subnet)
        # self.spsessions[2].execute('subnet %s advertize enable' % dst_tg_subnet)

        if 0 < self.vxoa_version <= 816:
            self.step.genStep("NEED TO REMOVE IF EXIST lan side route(bug 33036)")
            self.step.genStep(("DE-ECV: ip datapath route 0.0.0.0 /0 " + lab_credentials.get('ip_0901') + " metric 10"))
            self.step.genStep(("Site2-ECV: ip datapath route 0.0.0.0 /0 " + lab_credentials.get('ip_0922') + " metric 10"))
            self.step.genStep(("Site2-ECV2: ip datapath route 0.0.0.0 /0 " + lab_credentials.get('ip_0922') + " metric 10"))
            self.spsessions[0].execute(('no ip datapath route 0.0.0.0 /0 %s') % self.vr3_g1)
            self.spsessions[1].execute(('no ip datapath route 0.0.0.0 /0 %s') % self.vr8_g1)
            self.spsessions[2].execute(('no ip datapath route 0.0.0.0 /0 %s') % self.vr8_g1)

            self.step.genStep("Add Lan side route on %s for %s" % (self.sp_name[0], self.tgs_name[0]))
            src_tg_dp = re.findall(r'.*\.', self.tb_params["dc-tg3-eth1"])[0] + '0 /24'
            self.spsessions[0].execute('ip datapath route %s %s' % (src_tg_dp, self.vr3_g1))
            self.step.genStep("Add Lan side route on %s for %s" % (self.sp_name[1], self.tgs_name[1]))
            dst_tg_dp = re.findall(r'.*\.', self.tb_params["site2-tg1-eth1"])[0] + '0 /24'
            self.spsessions[1].execute('ip datapath route %s %s' % (dst_tg_dp, self.vr8_g1))
            self.step.genStep("Add Lan side route on %s for %s" % (self.sp_name[2], self.tgs_name[1]))
            dst_tg_dp = re.findall(r'.*\.', self.tb_params["site2-tg1-eth1"])[0] + '0 /24'
            self.spsessions[2].execute('ip datapath route %s %s' % (dst_tg_dp, self.vr8_g1))
        else:
            self.step.genStep("Add subnet for tg")
            src_tg_subnet = re.findall(r'.*\.', self.tb_params["dc-tg3-eth1"])[0] + '0/24'
            self.spsessions[0].execute('subnet %s advertize enable' % src_tg_subnet)
            self.spsessions[0].execute('subnet %s nexthop %s' % (src_tg_subnet, self.vr3_g1))
            self.spsessions[0].execute('subnet %s nexthop %s dir from-wan' % (src_tg_subnet, self.vr3_g1))
            self.spsessions[0].execute('subnet %s nexthop %s metric 10' % (src_tg_subnet, self.vr3_g1))
            dst_tg_subnet = re.findall(r'.*\.', self.tb_params["site2-tg1-eth1"])[0] + '0/24'
            self.spsessions[1].execute('subnet %s advertize enable' % dst_tg_subnet)
            self.spsessions[1].execute('subnet %s nexthop %s' % (dst_tg_subnet, self.vr8_g1))
            self.spsessions[1].execute('subnet %s nexthop %s dir from-wan' % (dst_tg_subnet, self.vr8_g1))
            self.spsessions[1].execute('subnet %s nexthop %s metric 10' % (dst_tg_subnet, self.vr8_g1))
            self.spsessions[2].execute('subnet %s advertize enable' % dst_tg_subnet)
            self.spsessions[2].execute('subnet %s nexthop %s' % (dst_tg_subnet, self.vr8_g1))
            self.spsessions[2].execute('subnet %s nexthop %s dir from-wan' % (dst_tg_subnet, self.vr8_g1))
            self.spsessions[2].execute('subnet %s nexthop %s metric 10' % (dst_tg_subnet, self.vr8_g1))

        self.step.genStep("Create Tunnels")
        self.__configTunnels()

        self.step.genStep("Config Route Policies")
        self.__configRoutePolicies()

        self.step.genStep("Config PBR on VR3 G2 next-hop to DC-ECV lan0, It's done.")
        self.vrs[0]['vr_sess'].execute("", timeout=120)
        self.vrs[0]['vr_sess'].execute("conf t")
        self.vrs[0]['vr_sess'].execute(("no ip route " + lab_credentials.get('ip_0925') + " 255.255.255.0 " + lab_credentials.get('ip_0900')))
        self.vrs[0]['vr_sess'].execute(("ip route " + lab_credentials.get('ip_0925') + " 255.255.255.0 " + lab_credentials.get('ip_0900')))
        self.vrs[0]['vr_sess'].execute("end")
        time.sleep(15)

        self.step.genStep("Config PBR on VR8 G3 next-hop to Site2-ECV lan0, It's done.")
        self.vrs[1]['vr_sess'].execute("", timeout=120)
        self.vrs[1]['vr_sess'].execute("conf t")
        self.vrs[1]['vr_sess'].execute(("no ip route " + lab_credentials.get('ip_0909') + " 255.255.255.0 " + lab_credentials.get('ip_0921')))
        self.vrs[1]['vr_sess'].execute(("ip route " + lab_credentials.get('ip_0909') + " 255.255.255.0 " + lab_credentials.get('ip_0921')))
        self.vrs[1]['vr_sess'].execute("end")
        time.sleep(15)

        self.step.genStep("Config Flow Redirection on mgmt1")
        self.__configFlowRedirection(1, 'mgmt1')
        self.__configFlowRedirection(2, 'mgmt1')

        self.step.genStep("Sleep 30 seconds before the peer state is OK")
        time.sleep(30)

        self.step.genStep("Verify Cluster State")
        self.__verifyClusterState(1, 'mgmt1')
        self.__verifyClusterState(2, 'mgmt1')

        self.step.genStep("Erase network memory")
        self.__systemNetworkMemoryErase()

        self.step.genStep("Send tcpperf flow and verify Flow Redirection")
        self.__sendFlowAndVerify()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Abort Traffic.')
            # abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            for num, sess in enumerate(self.spsessions):
                sess.execute('active-flows reset-all')

            self.step.genStep('Close TGs.')
            clearAllTgInfos(self.tgs)

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep('Disable Hairpin.')
            self.__configHairPin(1, 'disable')
            self.__configHairPin(2, 'disable')

            self.step.genStep(('Remove advertise 0.0.0.0/0'))
            self.__setHubAppliance(-1)

            self.step.genStep('Remove route policies')
            for sess in self.spsessions:
                deleteRoutePolicies(sess)

            self.step.genStep('Remove tunnels')
            deleteTunnel(self.spsessions, wait_time=15)

            self.step.genStep('Remove cluster interface settings')
            self.__clearOldClusterPeer(1)
            self.__clearOldClusterPeer(2)

            if 0 < self.vxoa_version <= 816:
                self.step.genStep("Remove Lan side route on %s for %s" % (self.sp_name[0], self.tgs_name[0]))
                src_tg_dp = re.findall(r'.*\.', self.tb_params["dc-tg3-eth1"])[0] + '0 /24'
                self.spsessions[0].execute('no ip datapath route %s %s' % (src_tg_dp, self.vr3_g1))
                self.step.genStep("Remove Lan side route on %s for %s" % (self.sp_name[2], self.tgs_name[1]))
                dst_tg_dp = re.findall(r'.*\.', self.tb_params["site2-tg1-eth1"])[0] + '0 /24'
                self.spsessions[1].execute('no ip datapath route %s %s' % (dst_tg_dp, self.vr8_g1))
            else:
                self.step.genStep("Remove subnet for tg")
                src_tg_subnet = re.findall(r'.*\.', self.tb_params["dc-tg3-eth1"])[0] + '0/24'
                self.spsessions[0].execute('no subnet %s' % src_tg_subnet)
                self.spsessions[0].execute('no subnet %s nexthop %s' % (src_tg_subnet, self.vr3_g1))
                dst_tg_subnet = re.findall(r'.*\.', self.tb_params["site2-tg1-eth1"])[0] + '0/24'
                self.spsessions[1].execute('no subnet %s' % dst_tg_subnet)
                self.spsessions[1].execute('no subnet %s nexthop %s' % (dst_tg_subnet, self.vr8_g1))
                self.spsessions[2].execute('no subnet %s' % dst_tg_subnet)
                self.spsessions[2].execute('no subnet %s nexthop %s' % (dst_tg_subnet, self.vr8_g1))

            for sess in self.spsessions:
                sess.execute('flow-redirection disable')
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)