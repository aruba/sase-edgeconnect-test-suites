import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade_flowredirection,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestFlowRedirectionConfiguredUpgrade
]
class TestFlowRedirectionConfiguredUpgrade(TestCase):
    """
    vxoa-4389:TC#47_Flow Redirection Configured & Upgrade
    works on offshore3 test bed
    author: ytan
    """
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.skip_errors = True

    def __getCurrentVersion(self, spsession):
        """
        Get current appliance version.
        """
        response = spsession.execute("show version")
        version = re.findall(r'ECOS ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version

    def __installImage(self):
        """
        Upgrade appliance with specific image version using CLI.
        """
        self.step.genInfo("Image '%s' will be installed." % self.image)
        self.step.genInfo(self.spsessions[0].execute("image upgrade http://mi3/builds/latest/image-%s.img" % self.image))
        time.sleep(5)
        self.step.genInfo(self.spsessions[1].execute("image upgrade http://mi3/builds/latest/image-%s.img" % self.image))

    def __systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def __configTunnels(self):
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
        for i, sess in enumerate(self.spsessions):
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (self.exp_tn[i], self.sp_names[i]))
            count = 0
            for j in range(20):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == self.exp_tn[i]:
                    break
                time.sleep(10)
            assert_equal(count, self.exp_tn[i])

    def __configAutoTunnelsAndSubnets(self):
        for sess in self.spsessions:
            self.step.genStep("Enable 'Automatically establish tunnels' and 'Use shared subnet information'")
            sess.execute("system auto-tunnel enable")
            self.step.genStep("Enable 'Use shared subnet information'")
            configSubnetsSharing(sess, 'enable')
            self.step.genStep("Enable 'Automatically include local subnets'")
            configLocalSubnetsSharing(sess, 'enable')

    def __configRoutePolicies(self):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep('Delete all Route Policies on %s.' % self.sp_names[num])
            deleteRoutePolicies(sess)
            sp_version = getApplianceVersion(sess)
            self.step.genStep('Get %s version: %s' % (self.sp_names[num], sp_version))
            self.step.genStep('Add new Route Policies on %s.' % self.sp_names[num])
            for rp in self.routeMaps:
                if rp[-1] == num:
                    route_idx = 'route-map map1 %s ' % rp[0]
                    scr_ip = re.findall(r'.*\.', rp[1])[0] + '0/24'
                    dst_ip = re.findall(r'.*\.', rp[2])[0] + '0/24'
                    route_mat = "match protocol ip %s %s app any dscp any vlan any" % (scr_ip, dst_ip)
                    route_dst = 'set %s ' % rp[3]
                    route_fb = "if-down %s" % rp[4] if rp[3] else ""
                    sess.execute(route_idx + 'comment ""')
                    sess.execute(route_idx + route_mat)
                    sess.execute(route_idx + route_dst + route_fb)
                    sess.execute('show route-map map1')

    def __configFlowRedirection(self, state='enable'):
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
            sess.execute("no interface mgmt1 shutdown")
            sess.execute('cluster interface %s' % self.cluster_if)
            sess.execute('cluster peer %s' % self.flow_redirection[self.cluster_if][sp])
            sess.execute('flow-redirection wait-time %s' % self.fr_waittime)
            sess.execute('flow-redirection %s' % state)
            sess.execute('write memory')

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

    def __verifyFlowRedirection(self, fr_from, fr_to):
        self.step.genStep("Verify Appliance that receives SYN takes the ownership")
        output = self.spsessions[fr_from].execute('show flow-redirection')
        from_data = re.findall(r'TOTAL:\s*(\d+)\s*(\d+)\s*(\d+)', output, re.M)
        self.step.genStep("Flow Redirected on %s, From Peer: %s" % (self.sp_names[fr_from], from_data[0][0]))
        assert_true(int(from_data[0][1]) > 0)

        self.step.genStep("And the other appliance in cluster redirect flow to owner")
        output = self.spsessions[fr_to].execute('show flow-redirection')
        to_data = re.findall(r'TOTAL:\s*(\d+)\s*(\d+)\s*(\d+)', output, re.M)
        self.step.genStep("Flow Redirected on %s, To Owner: %s" % (self.sp_names[fr_to], to_data[1][0]))
        assert_true(int(to_data[1][1]) > 0)

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)

        # CLI Sessions for both appliances
        self.tb = GmsTestGlobals.getTestbed().name

        self.orig_version = ApMgmGlobals.getApVer()
        self.image_url = "http://mi3/builds/latest/image-%s.img"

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
        self.tg_metrics = [60, 60, 40, 40, 60, 40]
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
                [10, 'wan0', self.vrrp_w, 128],
                [11, 'lan0', self.vrrp_l, 128]
            ],
            '3': [
                [10, 'wan0', self.vrrp_w, 100],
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
        # Flow
        self.app_name = 't_120'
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
        self.expected_traffic = {
            '0': [10, 'Yes', 'Auto Routed - Route Policy Override']
        }
        # Route Policies
        self.route_policies = []
        # Opt Policies
        self.opt_policies = []
        self.src_tg = 2
        self.dst_tg = 0
        # Route Policies
        self.route_policies = [
            # [Priority, Source TG, Dest TG, Destination, Fallback, Appliance]
            [10, 0, 2, 'tunnel sp1_sp4', 'pass-through', 0],
            [10, 0, 2, 'tunnel sp2_sp4', 'pass-through', 1]
        ]
        # Flow Redirection Ownership and Cluster
        self.fr_ownership = 1
        self.fr_cluster = 0
        # Opt Policies
        self.opt_policies = [
            # [Priority, Match, Protocol, Network, Payload, Header, TCP, Comment, Appliance]
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'disable', 'VXOA-28678', 0],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'disable', 'VXOA-28678', 1],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'disable', 'VXOA-28678', 2],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'disable', 'VXOA-28678', 3]
        ]
        self.expected_traffic = {
            '1': [10, 'No', 'Auto Routed']
        }
        self.init()
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.components = ApMgmGlobals.getTestbed().testbed['components']

        # Overlay
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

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

        self.routeMaps = [
            # [Priority, Match Cirteria IP Source, Match Cirteria IP Dest, Destination, Fallback, Appliance]
            [10, self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip'], 'tunnel g2b', 'pass-through', 1],
            [10, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], 'tunnel b2g', 'pass-through', 2],
        ]
        self.beyond82 = compareApplianceVersion(ApplianceSession(ApMgmGlobals.getAppliance()), '8.2')
        self.beyond83 = compareApplianceVersion(ApplianceSession(ApMgmGlobals.getAppliance()), '8.3')
        if self.beyond83:
            self.step.genInfo("Current version is 8.3, So change to 8.1/8.2 > 8.3")
            self.prev_version = ['8.1', '8.2']
            self.next_version = [self.orig_version, self.orig_version]
        elif self.beyond82:
            self.step.genInfo("Current version is 8.2, So change to 8.0/8.1 > 8.2")
            self.prev_version = ['8.0', '8.1']
            self.next_version = [self.orig_version, self.orig_version]
        else:
            self.prev_version = ['8.0']
            self.next_version = ['8.1']

    def before(self):
        self.__configDHRMWCCP()
        self.__configILRMVRRP()
        self.__configSubnetSharing()
        self.__configTGSubnets()
        self.__configLanSideRoute()
        self.__configSameSiteName()
        self.__configFlowRedirection()

    def after(self):
        self.__configFlowRedirection('disable')
        self.__configLanSideRoute('disable')
        self.__configTGSubnets('disable')
        self.__configSubnetSharing('disable')
        self.__configILRMVRRP('disable')
        self.__configDHRMWCCP('disable')

    def installAppliance(self, version):
        self.image_url = "http://hq-img-srv/builds/releases/%s/image-%s.zip"
        for i in range(4):
            self.step.genStep("Start to install on %s." % self.sp_names[i])
            image_url = self.image_url % (version, version)
            self.__upgrade_func(self.spsessions[i], image_url)

        # Making it 200 for now, once everything is verified it can be reduced to 100
        time.sleep(200)

        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def __upgrade_func(self, app_session, image_url):
        """ Upgrade Appliance

        :param app_session:
        :param latest_build:
        :param image_url:
        :return:
        """
        resp = app_session.execute("image install " + image_url)
        if "Download/Install is in progress" in resp:
            # now poll for completion
            start = time.time()
            while True:
                resp = app_session.execute("show image status")
                if "The image file is not found" in resp:
                    logger.info("Unable to find image file at url: " + image_url)
                    return

                if "Installed the boot image successfully" in resp:
                    time.sleep(5)
                    app_session.execute("boot system next")
                    time.sleep(2)
                    app_session.execute("write memory", timeout=50)
                    time.sleep(2)

                    app_session.execute('reboot empty-db')
                    time.sleep(2)
                    session.waitForAppliancesToReboot([app_session], unreachableTimeout=300,
                                                      rebootTimeout=300)
                    app_session.close()
                    # Move the below wait time to installAppliance once all appliances are rebooted
                    #time.sleep(100)
                    return
                else:
                    time.sleep(10)
                    if (time.time() - start) > 600:
                        logger.info("Timed out downloading image from url:" + image_url + " last resp: " + resp)
                        return

        else:
            logger.info("Unable to download image from url: " + image_url)
            return

        logger.info(app_session.session['mgmt_addr'] + ": Image upgraded successfully from url:" + image_url)

    def test_FlowRedirectionConfiguredUpgrade(self):
        for i in range(len(self.prev_version)):
            self.mx_version = self.prev_version[i]
            self.nx_version = self.next_version[i]

            self.step.genStep("Start to testing from %s to %s......" % (self.mx_version, self.nx_version))

            self.step.genStep("Install Mx on spa/spb.")
            if not self.__getCurrentVersion(self.spsessions[0]).startswith(self.mx_version) or not self.__getCurrentVersion(self.spsessions[1]).startswith(self.mx_version):
                latest_release_version = appliancehelper.getLatestReleaseImageVersion(self.mx_version)
                self.installAppliance(latest_release_version)

                self.step.genStep("Verify appliance is installed correctly.")
                assert_true(latest_release_version in self.__getCurrentVersion(self.spsessions[0]))

                list(map(lambda x: x.close(), self.spsessions))
                self.spsessions = [ApplianceSession(x) for x in self.sps]

            # self.step.genStep("Carry out 'reboot empty-db' on the appliances")
            for i in range(4):
                try:
                    self.spsessions[i].execute('reboot empty-db')
                except Exception as e:
                    self.step.genWarning("Exception: %s" % e)
                finally:
                    session.waitForAppliancesToReboot([self.spsessions[i]], unreachableTimeout=300, rebootTimeout=300)
                    time.sleep(50)
                    self.spsessions[i].close()
                    self.spsessions[i] = ApplianceSession(self.sps[i])

            for i in range(4):
                list(map(lambda x: self.spsessions[i].execute(x), self.sps[i]['init_script'].split('\r\n')))

                if self.mx_version.startswith("7.3") or self.mx_version.startswith("8.0"):
                    if self.sps[i]['name'] == "offshore3-vxa":
                        list(map(lambda x: self.spsessions[i].execute(x), self.components['offshore3-1-73-80']['init_script'].split('\r\n')))
                    if self.sps[i]['name'] == "offshore3-vxa2":
                        list(map(lambda x: self.spsessions[i].execute(x), self.components['offshore3-2-73-80']['init_script'].split('\r\n')))
                    if self.sps[i]['name'] == "offshore3-vxb":
                        list(map(lambda x: self.spsessions[i].execute(x), self.components['offshore3-3-73-80']['init_script'].split('\r\n')))
                    if self.sps[i]['name'] == "offshore3-vxb2":
                        list(map(lambda x: self.spsessions[i].execute(x), self.components['offshore3-4-73-80']['init_script'].split('\r\n')))

            for spsession in self.spsessions:
                spsession.execute('wr m')
                spsession.execute('reboot')

            session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=300, rebootTimeout=300)
            time.sleep(10)
            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]

            self.step.genStep("Create ipsec tunnels between the two appliances on Wan0/Wan1 interfaces")
            self.before()

            self.__configTunnels()
            self.__configRoutePolicies()
            self.__configQosPolicies()
            self.__configOptPolicies()

            self.__systemNetworkMemoryErase()
            self.__abortTraffic()

            self.__test_Flow()
            if self.beyond83:
                for sp, sess in enumerate(self.spsessions):
                    self.step.genInfo("Before upgrade, show ip route on %s" % self.sp_names[sp])
                    sess.execute("show ip route")
                    sess.execute("interface mgmt1 shutdown")

            self.step.genStep("Upgrade the appliances to version Nx")
            self.image = appliancehelper.getLatestImageVersion(self.nx_version)

            location = "http://hq-img-srv/builds/latest/image-%s.img" % self.image
            self.__update_image_cli(location)

            self.__reboot_appliance()

            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]

            if self.beyond83:
                for sp, sess in enumerate(self.spsessions):
                    self.step.genInfo("After upgrade, show ip route on %s" % self.sp_names[sp])
                    sess.execute("show ip route")
                    sess.execute("no interface mgmt1 shutdown")

            self.step.genStep("Verify appliance is installed correctly.")
            assert_true(self.nx_version in self.__getCurrentVersion(self.spsessions[0]))
            assert_true(self.nx_version in self.__getCurrentVersion(self.spsessions[1]))

            self.step.genStep("Verify that traffic flow as per the above mentioned criteria")
            self.__test_Flow()

    def __initiateTCPTraffic(self):
        self.step.genStep("Send TCP traffic from %s to %s" % (self.tg_names[self.src_tg], self.tg_names[self.dst_tg]))
        sendTrafficsOnPortsByTcpPerf(self.tgs[self.dst_tg], self.tgs[self.src_tg], ports=self.ports)
        self.step.genInfo("Sleep 30 seconds")
        time.sleep(30)

    def __abortTraffic(self, is_wait=1, wait_time=15):
        self.step.genStep("Abort traffic")
        abortSendTrafficsByTcpPerf(self.tgs[self.dst_tg], self.tgs[self.src_tg])
        if is_wait == 1:
            self.step.genInfo("Sleep %s seconds" % wait_time)
            time.sleep(wait_time)

    def __configQosPolicies(self, state='enable'):
        self.step.genStep("Config(%s) Qos Policies" % state)
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep('Delete all Qos Policies on %s.' % self.sp_names[sp])
            deleteQoSPolicies(sess)

    def __configOptPolicies(self, state='enable'):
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

    def __configDHRMWCCP(self, state='enable'):
        if state == 'disable':
            self.step.genStep("Remove Service Group and Disable DHRM WCCP")
            for key, in self.service_group:
                sp = int(key)
                sess = self.spsessions[sp]
                for sg in self.service_group[str(sp)]:
                    sess.execute("no wccp %s" % sg[0])
                sess.execute("wccp disable")
                sess.execute("write memory")
        else:
            self.step.genStep("Config DHRM WCCP: SP1 is active (weight 100) and SP2 as backup (weight 0)")
            for key, in self.service_group:
                sp = int(key)
                sess = self.spsessions[sp]
                self.step.genStep("Enable WCCP on appliance %s" % self.sp_names[sp])
                self.spsessions[sp].execute("no interface mgmt1 shutdown")
                self.spsessions[sp].execute("wccp enable")
                self.spsessions[sp].execute("no wccp 53")
                self.spsessions[sp].execute("no wccp 57")
                for sg in self.service_group[str(sp)]:
                    self.step.genStep("Add WCCP Service Group %s on appliance %s" % (sg[0], self.sp_names[sp]))
                    cmd = " router %s protocol %s interface %s priority %s " % (sg[1], sg[2], sg[3], sg[4])
                    cmd += " forwarding-method %s weight %s" % (sg[5], sg[6])
                    sess.execute("no wccp %s" % sg[0])
                    sess.execute("wccp %s %s" % (sg[0], cmd))
                    sess.execute("wccp %s assignment-method %s assignment-detail %s" % (sg[0], sg[7], sg[8]))
                    sess.execute("wccp %s compatibility-mode %s" % (sg[0], sg[9]))
                    sess.execute("wccp %s force-l2-return %s" % (sg[0], sg[10]))
                    sess.execute("wccp %s admin up" % sg[0])
            self.step.genStep("Sleep 30 seconds")
            time.sleep(30)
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

    def __configILRMVRRP(self, state='enable'):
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
                sess.execute("write memory")

        if state == 'enable':
            self.step.genStep("Sleep 30 seconds")
            time.sleep(30)
            for key in self.vrrp_config:
                sp = int(key)
                self.step.genStep("Verify VRRP status on appliance %s" % self.sp_names[sp])
                vrrp_st = self.vrrp_status[sp - 2]
                vrrp_cnt = 0
                for num in range(20):
                    ret = self.spsessions[sp].execute("show vrrp brief")
                    vrrp_cnt = ret.count(vrrp_st)
                    if vrrp_cnt == len(self.vrrp_config[str(key)]):
                        self.step.genInfo("%s,Loop:%s,VRRP:%s,State:%s" % (self.sp_names[sp], num, vrrp_cnt, vrrp_st))
                        break
                    time.sleep(10)
                assert_equal(vrrp_cnt, len(self.vrrp_config[str(key)]))

    def __configHairPin(self, state='enable'):
        self.step.genStep("%s hair-pinning on all the other appliances" % state.capitalize())
        for num, sess in enumerate(self.spsessions):
            sess.execute("system int-hairpin %s" % state)
            sess.execute("write memory")
            time.sleep(5)

    def __configSubnetSharing(self, state='enable'):
        self.step.genStep("%s Subnet Sharing" % state.capitalize())
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (state.capitalize(), self.sp_names[sp]))
            configSubnetsSharing(sess, state)
            time.sleep(5)
            self.step.genStep("%s 'Automatically include local LAN/WAN subnets'" % state.capitalize())
            configLocalSubnetsSharing(sess, state)
            time.sleep(5)

    def __configTGSubnets(self, state='enable'):
        self.step.genStep("Config TG Subnet")
        for cs in self.config_subnets:
            sp = cs[-1]
            if state == 'enable':
                self.step.genStep("%s advertises subnets: %s, metric: %s" % (self.sp_names[sp], cs[0], cs[1]))
                self.spsessions[sp].execute("no subnet %s" % cs[0])
                self.spsessions[sp].execute("subnet %s advertize enable" % cs[0])
                self.spsessions[sp].execute("subnet %s metric %s" % (cs[0], cs[1]))
            else:
                self.spsessions[sp].execute("no subnet %s" % cs[0])

    def __configLanSideRoute(self, state='enable'):
        self.step.genStep("Config Lan side route")
        for lsr in self.lan_side_route:
            sp = lsr[-1]
            self.step.genStep('%s LAN side route on %s' % (state.capitalize(), self.sp_names[sp]))
            self.spsessions[sp].execute("no ip datapath route %s %s" % (lsr[0], lsr[1]))
            if state == 'enable':
                self.spsessions[sp].execute("ip datapath route %s %s metric 10" % (lsr[0], lsr[1]))

    def __configSameSiteName(self):
        self.step.genStep('Configure same site name for DHRM WCCP cluster, and same for other two VRRP cluster')
        self.step.genStep("Get appliance(s) managed by Orchestrator")
        app_data = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("app_data: %s" % app_data)
        for sp, appliance in enumerate(app_data):
            sp_name = self.sp_names[0] if sp <= 1 else self.sp_names[2]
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

    def __test_Flow(self):
        self.__initiateTCPTraffic()
        self.step.genInfo("Sleep 15 seconds.")
        time.sleep(15)
        self.__verifyFlowRedirection(self.fr_ownership, self.fr_cluster)
        self.__abortTraffic()

    def __update_image_cli(self, location):
        retVal = 0
        # image boot next
        for i in range(4):
            self.spsessions[i].execute('boot system next')
            cliCmd = 'image install {}'.format(location)
            cliRet = self.spsessions[i].execute(cliCmd)
            # check if the image "in progress"
            if "in progress" in cliRet:
                self.step.genStep('Download and Install in progress')
        time.sleep(5)

        self.step.genStep('Wait 15 seconds to check if download is happening')
        time.sleep(5)
        # Fixme, test should stop if no Download is detected as if image name is wrong
        cnt = 0
        while cnt < 20:
            cliRet = self.spsessions[3].execute('show image status')
            cnt += 1
            if '100%' in cliRet:
                if cnt > 0:
                    self.step.genStep('Download done')
                    retVal += 1
                break
            else:
                self.step.genStep('Download status check attempt {0}'.format(cnt))
            time.sleep(10)
        time.sleep(20)

        return retVal

    def __reboot_appliance(self):
        # reboot
        for i in range(4):
            self.spsessions[i].execute('wr m')
            self.spsessions[i].execute('reboot')
        session.waitForAppliancesToReboot(self.spsessions)
        time.sleep(50)

    def tearDown(self):
        try:
            # self.step.genStep('Restore all appliances to the original version.')
            # UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
            self.step.genStep('Restore settings')
            self.__abortTraffic(0)

            self.__configQosPolicies('disable')
            self.__configOptPolicies('disable')

            self.step.genStep('Remove tunnels')
            deleteTunnel(self.spsessions)

            self.step.genStep('Close TGs.')
            clearAllTgInfos(self.tgs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("interface mgmt1 shutdown")
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
