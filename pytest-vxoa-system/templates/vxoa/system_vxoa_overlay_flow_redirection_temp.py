from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re, time

class SystemVxoaOverlayFlowRedirectionTemp(FlowsHelpers, unittest.TestCase):
    """
    Steps of this template:
    1.Config DHRM WCCP
    2.Config ILRM VRRP
    3.Config Subnet Sharing
    4.Config TG Subnets
    5.Config Same Site Name
    6.Config Flow Redirection
    7.Config Interfaces Label
    8.Config Overlay Manager Properties
    9.Config ACL
    10.Create Overlay
    11.Config Route Policies
    12.Config Qos Policies
    13.Config Opt Policies
    14.Erase System Network Memory
    15.Abort Traffic
    16.Initiate TCP Traffic
    17.Verify Appliance Ownership And Cluster Flow Redirection
    18.Verify Traffic Opt With TCP Acceleration

    author: jhuang
    """

    # Overload the 'init' method to initialize variables
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        drive_csv = os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv"
        self.drive_data = LoadDriveData.getDriveData(drive_csv)
        self.site_name = str(self.drive_data['site_name'][0])
        # variables
        self.sp_names = ['offshore3-vxa', 'offshore3-vxa2', 'offshore3-vxb', 'offshore3-vxb2']

        self.sys_mode = ['router', 'router', 'router-inline', 'router-inline']
        self.tg_names = ['offshore3-tga', 'offshore3-tga2', 'offshore3-tgb']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # SP1
        self.sp1_mgmt1 = self.tb_para['vxa-mgmt1-ip']
        self.sp1_wan0 = self.tb_para['vxa-wan0-ip']
        self.sp1_wan1 = self.tb_para['vxa-wan1-ip']
        # SP2
        self.sp2_mgmt1 = self.tb_para['vxa2-mgmt1-ip']
        self.sp2_wan0 = self.tb_para['vxa2-wan0-ip']
        self.sp2_wan1 = self.tb_para['vxa2-wan1-ip']
        # SP3
        self.sp3_mgmt1 = self.tb_para['vxb-mgmt1-ip']
        self.sp3_wan0 = self.tb_para['vxb-wan0-ip']
        self.sp3_lan0 = self.tb_para['vxb-lan0-ip']
        # SP4
        self.sp4_mgmt1 = self.tb_para['vxb2-mgmt1-ip']
        self.sp4_wan0 = self.tb_para['vxb2-wan0-ip']
        self.sp4_lan0 = self.tb_para['vxb2-lan0-ip']
        # TG eth1
        self.tg_eth1 = [self.tb_para['tga-eth1'], self.tb_para['tga2-eth1'], self.tb_para['tgb-eth1']]
        # VR Routers
        self.vr1_g23 = self.tb_para['3750E-G23']
        self.vr2_g23 = self.tb_para['3750F-G23']
        # TGs subnet
        self.tg_metrics = [70, 70, 50, 50, 70, 50]
        tg1_subnet = re.findall(r'.*\.', self.tg_eth1[0])[0] + '0/24'
        tg2_subnet = re.findall(r'.*\.', self.tg_eth1[1])[0] + '0/24'
        tg3_subnet = re.findall(r'.*\.', self.tg_eth1[2])[0] + '0/24'
        lan_subnet = re.findall(r'.*\.', self.tg_eth1[1])[0] + '0 /24'
        self.lan_side_route =[
            # [Subnet, Next-hop, Appliance]
            [lan_subnet, self.vr2_g23, 0],
            [lan_subnet, self.vr2_g23, 1]
        ]
        # Create Underlay tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['sp1_sp3', self.sp1_wan0, self.sp3_wan0, 0],
            ['sp1_sp4', self.sp1_wan0, self.sp4_wan0, 0],

            ['sp2_sp3', self.sp2_wan0, self.sp3_wan0, 1],
            ['sp2_sp4', self.sp2_wan0, self.sp4_wan0, 1],

            ['sp3_sp1', self.sp3_wan0, self.sp1_wan0, 2],
            ['sp3_sp2', self.sp3_wan0, self.sp2_wan0, 2],

            ['sp4_sp1', self.sp4_wan0, self.sp1_wan0, 3],
            ['sp4_sp2', self.sp4_wan0, self.sp2_wan0, 3]
        ]
        # Verify expected tunnels
        self.exp_tn = [2, 2, 2, 2]
        # WCCP
        self.service_group = {
            '0': [
                [51, self.vr1_g23, 'tcp', 'wan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
                [52, self.vr1_g23, 'udp', 'wan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
                [53, self.vr1_g23, 'icmp', 'wan0', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
                [55, self.vr2_g23, 'tcp', 'wan1', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
                [56, self.vr2_g23, 'udp', 'wan1', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable'],
                [57, self.vr2_g23, 'icmp', 'wan1', 128, 'either', 100, 'either', 'lan-ingress', 'ios', 'disable']
            ],
            '1': [
                [51, self.vr1_g23, 'tcp', 'wan0', 128, 'either', 0, 'either', 'lan-ingress', 'ios', 'disable'],
                [52, self.vr1_g23, 'udp', 'wan0', 128, 'either', 0, 'either', 'lan-ingress', 'ios', 'disable'],
                [53, self.vr1_g23, 'icmp', 'wan0', 128, 'either', 0, 'either', 'lan-ingress', 'ios', 'disable'],
                [55, self.vr2_g23, 'tcp', 'wan1', 128, 'either', 0, 'either', 'lan-ingress', 'ios', 'disable'],
                [56, self.vr2_g23, 'udp', 'wan1', 128, 'either', 0, 'either', 'lan-ingress', 'ios', 'disable'],
                [57, self.vr2_g23, 'icmp', 'wan1', 128, 'either', 0, 'either', 'lan-ingress', 'ios', 'disable']
            ]
        }
        self.wccp_status = ["ACTIVE, DESIGNATED", "BACKUP"]
        # VRRP
        self.vrrp_w = self.tb_para['VRRP_W']
        self.vrrp_l = self.tb_para['VRRP_L']
        self.vrrp_config = {
            '2': [
                [10, 'wan0', self.vrrp_w, 100],
                [11, 'lan0', self.vrrp_l, 200]
            ],
            '3': [
                [10, 'wan0', self.vrrp_w, 200],
                [11, 'lan0', self.vrrp_l, 100]
            ]

        }
        self.vrrp_status = ['master', 'backup']
        # Flow Redirection
        self.cluster_if = 'mgmt1'
        self.flow_redirection = {
            'mgmt1': [self.sp2_mgmt1, self.sp1_mgmt1, self.sp4_mgmt1, self.sp3_mgmt1]
        }
        # Set flow-redirection wait-time 500
        self.fr_waittime = 50
        # ACL
        self.acl_name = "test"
        self.acl_config = [
            [10, 'any', 'permit']
        ]
        # Overlay
        self.overlay_enable = True
        self.overlay_bonding_policy = 3
        self.overlay_cross_connect = False
        self.overlay_traffic_class = 1
        self.overlay_boost_traffic = False
        # Flow
        self.app_name = 'Ms_messenger'
        self.ports = ["1503"]
        self.src_tg = 2
        self.dst_tg = 0
        # Flow Redirection Ownership and Cluster
        self.verify_fr = True
        self.fr_ownership = 1
        self.fr_cluster = 0
        # Verify Flow Redirection on both side
        self.verify_fr_on_both = False
        self.other_fr_ownership = 3
        self.other_fr_cluster = 2
        # Verify traffic is optimized with TCP acceleration
        self.verify_tcp_acceleration = False
        # Verify Flow Details, e.g. route policy, tcp optimized, auto-opt status
        self.verify_flow_details = False
        self.verify_dos_monitored = False
        self.expected_traffic = {
            '0': [10, 'Yes', 'Auto Routed - Route Policy Override']
        }
        # Route Policies
        self.route_policies = []
        # Opt Policies
        self.opt_policies = []
        # Overload the 'init' method to initialize variables
        self.init()
        # SPs
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        # Flow Cli
        self.flowcli = FlowsCli()
        # Tunnel Cli
        self.tCli = TunnelsCli()
        # Overlay
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        if self.overlay_enable:
            self.lan_labels = self.gmsrest.getLANLabels()
            self.wan_labels = self.gmsrest.getWANLabels()
            self.step.genStep('Push labels')
            self.gmsrest.pushLabels()
        # Configured subnets
        self.config_subnets = [
            # [Subnet, Metric, Appliance]
            [tg1_subnet, self.tg_metrics[0], 0],
            [tg2_subnet, self.tg_metrics[1], 0],
            [tg1_subnet, self.tg_metrics[2], 1],
            [tg2_subnet, self.tg_metrics[3], 1],
            [tg3_subnet, self.tg_metrics[4], 2],
            [tg3_subnet, self.tg_metrics[5], 3]
        ]
        # vxoa version
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "first_3d_int")


    def configDHRMWCCP(self, state='enable'):
        if state == 'disable':
            self.step.genStep("Remove Service Group and Disable DHRM WCCP")
            for key, in self.service_group:
                sp = int(key)
                sess = self.spsessions[sp]
                for sg in self.service_group[str(sp)]:
                    sess.execute("no wccp %s" % sg[0])
                sess.execute("wccp disable")
        else:
            self.step.genStep("Config DHRM WCCP: SP1 is active (weight 100) and SP2 as backup (weight 0)")
            for key, in self.service_group:
                sp = int(key)
                sess = self.spsessions[sp]
                self.step.genStep("Enable WCCP on appliance %s" % self.sp_names[sp])
                self.spsessions[sp].execute("wccp enable")
                for sg in self.service_group[str(sp)]:
                    self.step.genStep("Add WCCP Service Group %s on appliance %s" % (sg[0], self.sp_names[sp]))
                    cmd  = " router %s protocol %s interface %s priority %s " % (sg[1], sg[2], sg[3], sg[4])
                    cmd += " forwarding-method %s weight %s" % (sg[5], sg[6])
                    sess.execute("no wccp %s" % sg[0])
                    time.sleep(2)
                    sess.execute("wccp %s %s" % (sg[0], cmd))
                    sess.execute("wccp %s assignment-method %s assignment-detail %s" % (sg[0], sg[7], sg[8]))
                    sess.execute("wccp %s compatibility-mode %s" % (sg[0], sg[9]))
                    sess.execute("wccp %s force-l2-return %s" % (sg[0], sg[10]))
                    sess.execute("wccp %s admin up" % sg[0])
            self.step.genStep("Sleep 60 seconds")
            time.sleep(60)
            for key in self.service_group:
                sp = int(key)
                self.step.genStep("Verify WCCP status on appliance %s" % self.sp_names[sp])
                wccp_st = self.wccp_status[sp]
                wccp_cnt = 0
                for num in range(20):
                    ret = self.spsessions[sp].execute("show wccp detail")
                    wccp_cnt = ret.count(wccp_st)
                    if wccp_cnt == len(self.service_group[str(key)]):
                        self.step.genInfo("%s,Loop:%s,WCCP:%s,State:%s" % (self.sp_names[sp], num, wccp_cnt, wccp_st))
                        break
                    time.sleep(10)
                assert_equal(wccp_cnt, len(self.service_group[str(key)]))

    def configILRMVRRP(self, state='enable'):
        if state == 'disable':
            self.step.genStep("Remove ILRM VRRP")
        else:
            self.step.genStep("Config ILRM VRRP: SP3 is master (priority 128) and SP4 as backup (priority 100)")

        for key, in self.vrrp_config:
            sp = int(key)
            sess = self.spsessions[sp]
            for rp in self.vrrp_config[str(sp)]:
                sess.execute("no interface %s vrrp %s" % (rp[1], rp[0]))
                if state == 'enable':
                    self.step.genStep("Add VRRP %s on appliance %s" % (rp[0], self.sp_names[sp]))
                    sess.execute('interface %s vrrp %s ip %s' % (rp[1], rp[0], rp[2]))
                    sess.execute('interface %s vrrp %s priority %s' % (rp[1], rp[0], rp[3]))
                    sess.execute('interface %s vrrp %s admin up' % (rp[1], rp[0]))

        if state == 'enable':
            self.step.genStep("Sleep 30 seconds")
            time.sleep(30)
            for key in self.vrrp_config:
                sp = int(key)
                self.step.genStep("Verify VRRP status on appliance %s" % self.sp_names[sp])
                vrrp_st = self.vrrp_status[sp-2]
                vrrp_cnt = 0
                for num in range(20):
                    ret = self.spsessions[sp].execute("show vrrp brief")
                    vrrp_cnt = ret.count(vrrp_st)
                    if vrrp_cnt >= 1:
                        self.step.genInfo("%s,Loop:%s,VRRP:%s,State:%s" % (self.sp_names[sp], num, vrrp_cnt, vrrp_st))
                        break
                    time.sleep(10)
                assert_equal(vrrp_cnt, 1)

    def configHairPin(self, state='enable'):
        self.step.genStep("%s hair-pinning on all the other appliances" % state.capitalize())
        for num, sess in enumerate(self.spsessions):
            sess.execute("system int-hairpin %s" % state)
            time.sleep(5)

    def configSubnetSharing(self, state='enable'):
        self.step.genStep("%s Subnet Sharing" % state.capitalize())
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (state.capitalize(), self.sp_names[sp]))
            configSubnetsSharing(sess, state)
            time.sleep(5)
            self.step.genStep("%s 'Automatically include local LAN/WAN subnets'" % state.capitalize())
            configLocalSubnetsSharing(sess, state)
            time.sleep(5)

    def configTGSubnets(self, state='enable'):
        self.step.genStep("Config TG Subnet")
        for cs in self.config_subnets:
            sp = cs[-1]
            if state=='enable':
                self.step.genStep("%s advertises subnets: %s, metric: %s" % (self.sp_names[sp], cs[0], cs[1]))
                self.spsessions[sp].execute("no subnet %s" % cs[0])
                self.spsessions[sp].execute("subnet %s advertize enable" % cs[0])
                self.spsessions[sp].execute("subnet %s metric %s" % (cs[0], cs[1]))
            else:
                self.spsessions[sp].execute("no subnet %s" % cs[0])

    def configLanSideRoute(self, state='enable'):
        self.step.genStep("Config Lan side route")
        for lsr in self.lan_side_route:
            sp = lsr[-1]
            self.step.genStep('%s LAN side route on %s' % (state.capitalize(), self.sp_names[sp]))
            if 0 < self.vxoa_version < 816:
                self.spsessions[sp].execute("no ip datapath route %s %s" % (lsr[0], lsr[1]))
                if state=='enable':
                    self.spsessions[sp].execute("ip datapath route %s %s metric 10" % (lsr[0], lsr[1]))
            else:
                lan_side_tg = lsr[0].strip().replace(" ", "")
                self.spsessions[sp].execute("no subnet %s nexthop %s" % (lan_side_tg, lsr[1]))
                if state=='enable':
                    self.spsessions[sp].execute("subnet %s nexthop %s" % (lan_side_tg, lsr[1]))
                    self.spsessions[sp].execute("subnet %s nexthop %s dir from-wan" % (lan_side_tg, lsr[1]))

    def configSameSiteName(self):
        self.step.genStep('Configure same site name for DHRM WCCP cluster, and same for other two VRRP cluster')
        self.step.genStep("Get appliance(s) managed by Orchestrator")
        app_data = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("app_data: %s" % app_data)
        for sp, appliance in enumerate(app_data):
            sp_name = self.sp_names[0] if self.site_name in appliance['hostName'] else self.sp_names[2]
            app_info = {
                "id": appliance['id'],
                "IP": appliance['ip'],
                "networkRole": appliance['networkRole'],
                "userName": appliance['userName'],
                "password": "",
                "webProtocolType": appliance['webProtocolType'],
                "site": "%s" % sp_name
            }
            self.step.genInfo("app_info: %s" % app_info)
            self.step.genStep("Modify %s appliance's site name to be %s" % (appliance['ip'], sp_name))
            ret = postGmsRestSession(GmsRestURL.APPLIANCE_NEPK % appliance['id'], app_info)
            self.step.genInfo("ret: %s" % ret)

    def configFlowRedirection(self, state='enable'):
        if state == 'disable':
            self.step.genStep("Disable Flow Redirection")
        else:
            self.step.genStep("Enable Flow Redirection on %s" % self.cluster_if)

        for sp, sess in enumerate(self.spsessions):
            output = sess.execute("show cluster")
            rows = output.split("\r\n")
            for num, line in enumerate(rows):
                first_char = line.strip()[:1]
                if first_char.isdigit():
                    self.step.genInfo("Found cluster peer: %s" % line)
                    cluster_peer = line.strip().split()[0]
                    self.step.genInfo("Remove cluster peer: %s" % cluster_peer)
                    sess.execute('no cluster peer %s' % cluster_peer)
            sess.execute('cluster interface %s' % self.cluster_if)
            sess.execute('no interface %s shutdown' % self.cluster_if, timeout=15)
            sess.execute('y', timeout=15)
            sess.execute('cluster peer %s' % self.flow_redirection[self.cluster_if][sp])
            sess.execute('flow-redirection wait-time %s' % self.fr_waittime)
            sess.execute('flow-redirection %s' % state)

        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

        if state == 'enable':
            for sp, sess in enumerate(self.spsessions):
                self.step.genStep("Verify Cluster State should be OK on %s" % self.sp_names[sp])
                tmp_cluster_if = ''
                tmp_cluster_ok = 0
                # Wait until the peer state is OK
                sess.execute(' ')
                for num in range(20):
                    response = sess.execute('show cluster')
                    tmp_cluster_if = re.findall(r'Cluster interface:\s*(\w+)', response, re.M)[0]
                    tmp_cluster_ok = response.count('OK')
                    if tmp_cluster_ok >= 1:
                        self.step.genInfo("Loop:%s, Cluster:%s, OK:%s" % (num, tmp_cluster_if, tmp_cluster_ok))
                        break
                    time.sleep(10)
                assert_equal(tmp_cluster_if, self.cluster_if)
                assert_true(tmp_cluster_ok >= 1)

    def configTunnels(self):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)
        # for i,sess in enumerate(self.spsessions):
        #     self.step.genStep("Verify %s tunnels are created and up/active on %s." % (self.exp_tn[i],self.sp_names[i]))
        #     count = 0
        #     for j in range(30):
        #         response = sess.execute("show tunnel summary")
        #         count = response.count("Up - Active")
        #         self.step.genInfo("%s tunnels are created and up/active." % count)
        #         if count == self.exp_tn[i]:
        #             break
        #         time.sleep(10)
        #     assert_equal(count, self.exp_tn[i])

    def configRoutePolicies(self, state='enable'):
        self.step.genStep("Config(%s) Route Policies" % state)
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep('Delete all Route Policies on %s.' % self.sp_names[sp])
            deleteRoutePolicies(sess)
            if state=='enable' and len(self.route_policies) > 0:
                sp_version = getApplianceVersion(sess)
                self.step.genStep('Get %s version: %s' % (self.sp_names[sp], sp_version))
                self.step.genStep('Add new Route Policies on %s.' % self.sp_names[sp])
                for rp in self.route_policies:
                    if rp[-1] == sp:
                        route_idx = 'route-map map1 %s ' % rp[0]
                        if rp[1] != "any":
                            scr_ip = re.findall(r'.*\.', self.tgs[rp[1]]['datapath_ip'])[0] + '0/24'
                            dst_ip = re.findall(r'.*\.', self.tgs[rp[2]]['datapath_ip'])[0] + '0/24'
                        else:
                            scr_ip = "any"
                            dst_ip = "any"
                        if sp_version == '8.0':
                            route_mat = "match protocol ip %s %s app any dscp any vlan any" % (scr_ip, dst_ip)
                        else:
                            route_mat = "match matchstr src_ip:%s,dst_ip:%s" % (scr_ip, dst_ip)
                        tunnel_summary = sess.execute("show tunnel summary")
                        pattern = r'tunnel_\d+'
                        matches = re.findall(pattern, tunnel_summary)
                        if 'tunnel tunnel_' in rp[3]:
                            rp[3] = 'tunnel ' + matches[1]

                        route_dst = 'set %s ' % rp[3]
                        if 'pass-through' in rp[3]:
                            route_fb = ""
                        else:
                            route_fb = "if-down %s" % rp[4]
                        sess.execute(route_idx + 'comment ""')
                        sess.execute(route_idx + route_mat)
                        sess.execute(route_idx + route_dst + route_fb)
                time.sleep(5)

    def configQosPolicies(self, state='enable'):
        self.step.genStep("Config(%s) Qos Policies" % state)
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep('Delete all Qos Policies on %s.' % self.sp_names[sp])
            deleteQoSPolicies(sess)

    def configOptPolicies(self, state='enable'):
        self.step.genStep("Config(%s) Opt Policies" % state)
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep('Delete all Opt Policies on %s.' % self.sp_names[sp])
            deleteOptPolicies(sess)
            if state=='enable' and len(self.opt_policies) > 0:
                sp_version = getApplianceVersion(sess)
                self.step.genStep('Get %s version: %s' % (self.sp_names[sp], sp_version))
                self.step.genStep('Add new Opt Policies on %s.' % self.sp_names[sp])
                for op in self.opt_policies:
                    if op[-1] == sp:
                        opt_mat = 'match matchstr %s' % op[1]
                        opt_set = 'set protocol-specific %s network-memory %s' % (op[2], op[3])
                        opt_set += ' payload %s header %s tcp %s' % (op[4], op[5], op[6])
                        opt_com = 'comment "%s"' % op[-2]
                        sess.execute('opt-map map1 %s %s' % (op[0], opt_mat))
                        sess.execute('opt-map map1 %s %s' % (op[0], opt_set))
                        sess.execute('opt-map map1 %s %s' % (op[0], opt_com))
                time.sleep(5)

    def configACL(self, state='enable'):
        self.step.genStep("Config(%s) ACL: %s" % (state, self.acl_name))
        for sp, sess in enumerate(self.spsessions):
            for acl in self.acl_config:
                if state=='disable':
                    self.step.genStep("Remove Access-List %s from appliance %s" % (acl[0], self.sp_names[sp]))
                    sess.execute('no access-list %s %s' % (self.acl_name, acl[0]))
                else:
                    self.step.genStep("Add Access-List %s on appliance %s" % (acl[0], self.sp_names[sp]))
                    sess.execute('access-list %s %s %s matchstr %s' % (self.acl_name, acl[0], acl[2], acl[1]))
                    sess.execute('access-list %s %s comment ""' % (self.acl_name, acl[0]))
            time.sleep(5)

    def configInterfaceLabel(self):
        self.step.genStep("Interface Lables, lan: [%s], wan: [%s]" % (self.lan_labels, self.wan_labels))
        self.step.genStep("Use label MPLS for SP1 wan0 SP2 wan0 and SP3 wan0")
        self.step.genStep("Use label Internet for SP1 wan1 SP2 wan1 and SP4 wan0")
        lan0_label = int(self.lan_labels['Data'])
        wan0_label = int(self.wan_labels['MPLS'])
        wan1_label = int(self.wan_labels['Internet'])
        self.step.genStep('Config interface labels on %s' % self.sp_names[0])
        self.spsessions[0].execute('system router rtr1 ip %s label %s' % (self.sp1_wan0, wan0_label))
        self.spsessions[0].execute('system router rtr2 ip %s label %s' % (self.sp1_wan1, wan1_label))
        self.step.genStep('Config interface labels on %s' % self.sp_names[1])
        self.spsessions[1].execute('system router rtr1 ip %s label %s' % (self.sp2_wan0, wan0_label))
        self.spsessions[1].execute('system router rtr2 ip %s label %s' % (self.sp2_wan1, wan1_label))
        self.step.genStep('Config interface labels on %s' % self.sp_names[2])
        self.spsessions[2].execute('system router rtr1 ip %s label %s' % (self.sp3_lan0, lan0_label))
        self.spsessions[2].execute('system router rtr2 ip %s label %s' % (self.sp3_wan0, wan0_label))
        self.step.genStep('Config interface labels on %s' % self.sp_names[3])
        self.spsessions[3].execute('system router rtr1 ip %s label %s' % (self.sp4_lan0, lan0_label))
        self.spsessions[3].execute('system router rtr2 ip %s label %s' % (self.sp4_wan0, wan1_label))

    def configOverlayManagerProperties(self, state='enable'):
        self.step.genStep("Config Overlay Manager Settings to %s auto flow re-classify" % state.capitalize())
        com_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        self.step.genInfo("Get com_data: \r\n%s" % com_data)
        com_data['enable'] = True if state=='enable' else False
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, com_data)
        self.step.genInfo(ret)

    def createOverlay(self):
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        self.step.genStep("Setup Overlay")
        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' in GMS Business Intent Overlays page." % ol)
        data = {
            "name": ol,
            'topology': {'topologyType': 1, 'hubs': []},
            "match": {"acl": self.acl_name},
            "useBackupOnBrownout": False,
            'crossConnect': self.overlay_cross_connect,
            'bondingPolicy': self.overlay_bonding_policy,
            'trafficClass': self.overlay_traffic_class,
            'boostTraffic': self.overlay_boost_traffic,
            "wanPorts": {"primary": [self.wan_labels['MPLS'],self.wan_labels['Internet']], "backup": []}
        }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep('Sleep 60 seconds')
        time.sleep(60)
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("Verify overlay(count:2)/underlay(count:2) tunnels are applied by overlay on %s" % sess.hostname)
            self.tCli.verifyTunnelsUpCount(sess, max_tun=4, loops=40, interval=20)

    def systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        time.sleep(10)

    def initiateTCPTraffic(self, number=1):
        self.step.genStep("Send TCP traffic from %s to %s" % (self.tg_names[self.src_tg], self.tg_names[self.dst_tg]))
        sendTrafficsOnPortsByTcpPerf(self.tgs[self.dst_tg], self.tgs[self.src_tg], ports=self.ports, number=number)
        self.step.genInfo("Sleep 30 seconds")
        time.sleep(30)

    def abortTraffic(self, is_wait=1, wait_time=15):
        self.step.genStep("Abort traffic")
        abortSendTrafficsByTcpPerf(self.tgs[self.dst_tg], self.tgs[self.src_tg])
        if is_wait==1:
            self.step.genInfo("Sleep %s seconds" % wait_time)
            time.sleep(wait_time)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        time.sleep(15)

    def verifyFlowRedirection(self, fr_from, fr_to, enabled = True):
        time.sleep(90)
        self.step.genStep("Verify Appliance that receives SYN takes the ownership")
        if enabled:
            for i in range(0,5):
                output = self.spsessions[fr_from].execute('show flow-redirection')
                from_data = re.findall(r'TOTAL:\s*(\d+)\s*(\d+)\s*(\d+)', output, re.M)
                self.step.genStep("Flow Redirected on %s, From Peer: %s" % (self.sp_names[fr_from], from_data[0][0]))
                if (i != 4) and (int(from_data[0][0]) == 0):
                    self.step.genInfo("flow redirection not seen, retrying again")
                    self.abortTraffic()
                    time.sleep(10)
                    self.initiateTCPTraffic()
                    time.sleep(10)
                else:
                    assert_true(int(from_data[0][0]) > 0)
                    break

        else:
            output = self.spsessions[fr_from].execute('show flow-redirection')
            from_data = re.findall(r'TOTAL:\s*(\d+)\s*(\d+)\s*(\d+)', output, re.M)
            self.step.genStep("Flow Redirected on %s, From Peer: %s" % (self.sp_names[fr_from], from_data[0][0]))
            assert_true(int(from_data[0][0]) == 0)

        self.step.genStep("And the other appliance in cluster redirect flow to owner")
        output = self.spsessions[fr_to].execute('show flow-redirection')
        to_data = re.findall(r'TOTAL:\s*(\d+)\s*(\d+)\s*(\d+)', output, re.M)
        self.step.genStep("Flow Redirected on %s, To Owner: %s" % (self.sp_names[fr_to], to_data[1][0]))
        if enabled:
            assert_true(int(to_data[1][0]) > 0)
        else:
            assert_true(int(to_data[1][0]) == 0)

    def getFlowDetail(self, sp, col=3, val='t_120'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details

        flows = filter(lambda x: str(x[col])==val, applianceGetBySp(RestURL.FLOWS, sp)['flows'])
        if flows == {}:
            self.step.genStep("Sleeping 20 second as no flows were found")
            time.sleep(20)
            flows = filter(lambda x: str(x[col]) == val, applianceGetBySp(RestURL.FLOWS_LAST5, sp)['flows'])
        details = {}
        for flow in flows:
            raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
            for info in raw_info:
                for tab in info.keys():
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in info[tab].keys():
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in dtl.keys():
                                details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())

        '''
        key_to_check = 'Inbound only. Limited information available'
        
        if key_to_check in details.get('General', {}).get('Route', {}):
            self.step.genInfo('limited information')
            self.abortTraffic()
            time.sleep(10)
            self.initiateTCPTraffic()
            time.sleep(10)
            flowDetailRest = self.getFlowDetail(sp=sp, col=3, val=self.app_name)
            details=flowDetailRest
        '''

        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def verifyTCPAcceleration(self, sp=0, exp_tcp_optimized='Yes'):
        self.step.genStep("Get TCP traffic Details from appliance %s" % self.sp_names[sp])
        # Get flows for specified columns, please see below col_name(col_num)
        # Application(3), IP1(9), Port1(10), IP2(16), Port2(17), Protocol(26), Outbound Tunnel(27),
        time.sleep(15)
        flowDetailRest = self.getFlowDetail(self.sps[sp], col=3, val=self.app_name)
        if flowDetailRest:
            self.step.genStep("Verify traffic is optimized with TCP acceleration")
            tcp_as = flowDetailRest['Optimization']['Optimization']['TCP Acceleration Status']
            if tcp_as:
                self.step.genInfo("TCP Acceleration Status: %s, Expected: %s" % (tcp_as, exp_tcp_optimized))
                assert_equal(tcp_as, exp_tcp_optimized)

    def verifyTrafficDetails(self):
        for key in self.expected_traffic:
            sp = int(key)
            exp_rp_priority = self.expected_traffic[str(sp)][0]
            exp_tcp_optimized = self.expected_traffic[str(sp)][1]
            exp_opt_status = self.expected_traffic[str(sp)][2]
            self.step.genStep("Verify traffic details on appliance: %s" % self.sp_names[sp])
            time.sleep(20)
            self.step.genStep("Get TCP traffic Details")
            # Get flows for specified columns, please see below col_name(col_num)
            # Application(3), IP1(9), Port1(10), IP2(16), Port2(17), Protocol(26), Outbound Tunnel(27),
            for i in range(0,5):
                flowDetailRest = self.getFlowDetail(self.sps[sp], col=3, val=self.app_name)
                if flowDetailRest != {}:
                    break
                else:
                    time.sleep(5)
            if flowDetailRest:
                self.step.genStep("Verify %s puts return traffic into same tunnel it arrived on" % self.sp_names[sp])
                ct_act = flowDetailRest['General']['Route']['Configured Tx Action']
                tx_act = flowDetailRest['General']['Route']['Tx Action']
                rx_act = flowDetailRest['General']['Route']['Rx Action']
                if ct_act or tx_act or rx_act:
                    self.step.genInfo("Configured Tx Action:%s, Tx Action:%s, Rx Action:%s" % (ct_act, tx_act, rx_act))
                    assert_equal(ct_act, tx_act)
                    assert_equal(tx_act, rx_act)

                self.step.genStep("Due to policy overwrite option in tcp options")
                auto_opt_status = flowDetailRest['General']['Route']['Auto-opt Status']
                if auto_opt_status:
                    self.step.genInfo("Auto-opt Status: %s, Expected: %s" % (auto_opt_status, exp_opt_status))
                    if exp_opt_status == "Auto/Policy Routed" or exp_opt_status == "Auto Routed" or exp_opt_status == "Auto Routed - Route Policy Override":
                            if auto_opt_status == "Auto Routed":
                                exp_opt_status = "Auto Routed"
                                # exp_rp_priority = "Enforce Overlay" + "/Enforce Return Path"
                            elif exp_opt_status == "Auto Routed - Route Policy Override":
                                exp_opt_status = "Auto Routed - Route Policy Override"
                            else:
                                exp_opt_status = "Policy Routed"
                                exp_rp_priority = "Enforce Overlay" + "/Enforce Return Path"
                    else:
                        exp_opt_status = "Policy Routed"
                    assert_equal(auto_opt_status,exp_opt_status)

                self.step.genStep("Verify traffic match on the route policy but it is over writing")
                priority = flowDetailRest['General']['Route']['Priority in Map']
                if priority:
                    self.step.genInfo("Priority in Map: %s, Expected: %s" % (priority, exp_rp_priority))
                    if exp_rp_priority == "Enforce Overlay":
                        assert_true(str(exp_rp_priority) in str(priority))
                    else:
                        assert_true(str(priority) in str(exp_rp_priority))

                self.step.genStep("Verify traffic is optimized with TCP acceleration")
                tcp_as = flowDetailRest['Optimization']['Optimization']['TCP Acceleration Status']
                if tcp_as:
                    self.step.genInfo("TCP Acceleration Status: %s, Expected: %s" % (tcp_as, exp_tcp_optimized))
                    assert_equal(tcp_as, exp_tcp_optimized)

    def before(self):
        self.configDHRMWCCP()
        self.configILRMVRRP()
        self.configSubnetSharing()
        self.configTGSubnets()
        self.configLanSideRoute()
        self.configSameSiteName()
        self.configFlowRedirection()

    def after(self):
        self.configFlowRedirection('disable')
        self.configLanSideRoute('disable')
        self.configTGSubnets('disable')
        self.configSubnetSharing('disable')
        self.configILRMVRRP('disable')
        self.configDHRMWCCP('disable')

    def restoreApplianceSettings(self):
        self.step.genStep("Restore Appliance Settings")
        for sp, sess in enumerate(self.spsessions):
            if sp <= 1:
                wccp_vrrp_str = 'wccp'
            if sp >=2 :
                wccp_vrrp_str = 'vrrp'
            cmds = filter(lambda x: wccp_vrrp_str in x, self.sps[sp]['init_script'].split('\r\n'))
            map(lambda x: sess.execute(x), cmds)
            sess.execute('write memory')
        time.sleep(60)

    def systemVxoaOverlayFlowRedirectionTemp(self):
        self.before()

        if self.overlay_enable:
            self.configInterfaceLabel()
            self.configOverlayManagerProperties()
            self.configACL()
            self.createOverlay()
        else:
            self.configTunnels()

        self.configRoutePolicies()
        self.configQosPolicies()
        self.configOptPolicies()

        self.systemNetworkMemoryErase()
        self.abortTraffic()
        time.sleep(10)
        self.initiateTCPTraffic()
        time.sleep(10)

        if self.verify_fr:
            self.verifyFlowRedirection(self.fr_ownership, self.fr_cluster)

        if self.verify_fr_on_both:
            self.verifyFlowRedirection(self.other_fr_ownership, self.other_fr_cluster)

        if self.verify_tcp_acceleration:
            self.verifyTCPAcceleration(self.fr_ownership)

        if self.verify_flow_details:
            #time.sleep(30)
            self.verifyTrafficDetails()
        if self.verify_dos_monitored:
            for sp in self.flow_sp:
                self.flowdetails = self.getDosFlowDetailRest(self.src_ip, self.dst_ip,
                                                             self.ports[0], sp)
                assert_equal(self.flowdetails['General']['Firewall Protection']['DoS Monitored'], 'Yes')


    def verifyClusterStatus(self, sps = '', status = 'OK'):
        pass_flag = 0
        if sps == '':
            sps= self.spsessions
        for num, sess in enumerate(sps):
            for i in range(0, 5):
                output = sess.execute("show cluster")
                status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
                if (status_reg_ex.group(2) == status):
                    self.step.genInfo("Clusters are in expected state %s" %status)
                    pass_flag = 1
                    break
                elif i < 4:
                    time.sleep(5)
                else:
                    self.step.genInfo("Clusters are not in expected state %s" %status)
        return pass_flag

    def configPeerPriority(self,sp,peer_sp="",prio=100,config=True):
        self.step.genInfo("Configure peer priority to create asymmetry")
        response = applianceGetBySp(RestURL.PEER_PRIORITY, sp)
        if config:
            prio_json = {
                peer_sp : int(prio)
            }
        else:
            prio_json = {}
        response= appliancePostBySp(RestURL.PEER_PRIORITY,prio_json, sp)
        self.step.genInfo(response)
        time.sleep(10)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings')
            self.abortTraffic(0)

            self.configRoutePolicies('disable')
            self.configQosPolicies('disable')
            self.configOptPolicies('disable')

            if self.overlay_enable:
                self.step.genStep('Remove applied overlay.')
                self.gmsrest.removeApplyOverlay()
                self.gmsrest.delOverlays()
                self.step.genStep('Sleep 15 seconds.')
                time.sleep(15)
                self.step.genStep('Remove ACL')
                self.configACL('disable')
            else:
                self.step.genStep('Remove tunnels')
                deleteTunnel(self.spsessions)

            self.step.genStep('Close TGs.')
            clearAllTgInfos(self.tgs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)