import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_ilrm_common,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_51825,
    pytest.mark.skip()
]
class Test_BGP_Bug_Fixed_51825(TestCase):
    """
    VXOA-52020: BGP community information passed between 8.1.7.x & 8.1.9.x;

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV', 'Site2-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR3-DC', 'VR8-Site2']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.s2_lan0 = self.tb_params['site2-ecv-lan0-ip']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr8_g1 = self.tb_params['VR8-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn_dc = 100
        self.bgp_asn_s2 = 200
        self.bgp_redistribute = 'enable'
        self.bgp_pwd = genRandomChar("alphabet", 8)
        # BGP config
        self.bgp_config = [
            [self.bgp_enable, self.bgp_asn_dc, self.dc_wan0, self.bgp_redistribute],
            [self.bgp_enable, self.bgp_asn_s2, self.s2_wan0, self.bgp_redistribute]
        ]
        # Branch on lan0
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'Branch'
        self.vr3_export = 4294967295
        # Branch lan0
        self.vr8_ip = self.vr8_g1
        self.vr8_asn = 208
        self.vr8_import = 'enable'
        self.vr8_metric = 0
        self.vr8_type = 'Branch'
        self.vr8_export = 4294967295

        # BGP Peers
        self.bgp_nbr_on_dc = [
            [self.vr3_ip, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.bgp_pwd]
        ]
        self.bgp_nbr_on_s2 = [
            [self.vr8_ip, self.vr8_asn, self.vr8_import, self.vr8_metric, self.vr8_type, self.vr8_export, self.bgp_pwd]
        ]
        # BGP config on VR
        self.bgp_on_vr = {
            '0': {
                'asn': self.vr3_asn,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 11,
                'neighbor': [
                    [self.dc_lan0, self.bgp_asn_dc, self.bgp_pwd, 60, 180, 0, 'HJR2']
                ],
                'route-map': [
                    ['HJR2', '1:11 2:22 3:33', '400 500 600', 100, 11]
                ],
                'subnet': [(lab_credentials.get('ip_2691')), (lab_credentials.get('ip_0895'))]
            },
            '1': {
                'asn': self.vr8_asn,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 21,
                'neighbor': [
                    [self.s2_lan0, self.bgp_asn_s2, self.bgp_pwd, 60, 180, 0, 'HJR2']
                ],
                'route-map': [
                    ['HJR2', '7:77 8:88', '900 999', 100, 21]
                ],
                'subnet': [(lab_credentials.get('ip_2714')), (lab_credentials.get('ip_0919'))]
            }
        }
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # subnet shared matrix
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'disable',
                'adv_bgp_community': ['disable', '1:234']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'disable',
                'adv_bgp_community': ['disable', '5:678']
            }
        }
        # Create tunnel between DC-ECV and Site2-ECV and Site2-ECV2
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.dc_wan0, 1]
        ]
        # Verify tunnels count
        self.exp_tn = [1, 1]

        # Appliance current version
        self.vxoa_init = getApplianceVersion(self.spsessions[0], 'full')
        self.image_init = "http://hq-img-srv/builds/latest/image-%s.img" % self.vxoa_init
        self.step.genInfo("vxoa_init: %s, image_init: %s" % (self.vxoa_init, self.image_init))
        # Test version
        self.vxoa_819n = appliancehelper.getLatestImageVersion('8.1.9')
        self.vxoa_817n = appliancehelper.getLatestImageVersion('8.1.7')
        self.step.genInfo("Test VXOA, vxoa_819n: %s, vxoa_817n: %s" % (self.vxoa_819n, self.vxoa_817n))
        # Test image
        self.image_819n = "http://hq-img-srv/builds/latest/image-%s.img" % self.vxoa_819n
        self.image_817n = "http://hq-img-srv/builds/latest/image-%s.img" % self.vxoa_817n
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def __configSubnetSharedOnSP(self):
        for key in self.subnet_shared_matrix:
            ssm = self.subnet_shared_matrix[str(key)]
            sp = int(key)
            sess = self.spsessions[sp]
            self.step.genStep("Config subnet shared on appliance: %s" % self.sp_name[sp])

            self.step.genStep("%s 'Use shared subnet information'" % ssm['adv_subnet'])
            sess.execute("system auto-subnet %s" % ssm['adv_subnet'])

            self.step.genStep("%s 'Automatically advertise local LAN subnets'" % ssm['adv_local_lan'])
            sess.execute("system auto-subnet add-local-lan %s" % ssm['adv_local_lan'])
            self.step.genStep("%s 'Automatically advertise local WAN subnets'" % ssm['adv_local_wan'])
            sess.execute("system auto-subnet add-local-wan %s" % ssm['adv_local_wan'])

            self.step.genStep("%s 'Redistribute learned BGP routes to SP peers'" % ssm['adv_bgp'])
            sess.execute('system auto-subnet bgp-redistribute %s' % ssm['adv_bgp'])

            self.step.genStep("%s 'Redistribute OSPF routes to Ecorg peers'" % ssm['adv_ospf'][0])
            sess.execute('system auto-subnet ospf-redistribute %s' % ssm['adv_ospf'][0])
            sess.execute('system auto-subnet ospf-redistribute metric %s' % ssm['adv_ospf'][1])
            sess.execute('system auto-subnet ospf-redistribute filter %s' % ssm['adv_ospf'][2])

            self.step.genStep("%s 'Include BGP Local ASN to routes sent to SD-WAN Fabric'" % ssm['adv_local_asn'])
            adv_asn_x = 'no' if ssm['adv_local_asn'] == 'disable' else ''
            sess.execute('%s system auto-subnet add-local-asn' % adv_asn_x)

            self.step.genStep("%s 'Tag BGP Communities to routes sent to SD-WAN Fabric'" % ssm['adv_bgp_community'][0])
            adv_comm_x = 'no' if ssm['adv_bgp_community'][0] == 'disable' else ''
            # adv_comm_y = 'add-lcl-communities' if not self.beyond_8200 else 'add-local-communities'
            adv_comm_y = 'add-lcl-communities'
            sess.execute('%s system auto-subnet %s' % (adv_comm_x, adv_comm_y))
            sess.execute('system auto-subnet local-communities %s' % ssm['adv_bgp_community'][1])
            sess.execute('wr m')

    def __configTunnels(self):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    #sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active
        for i, sess in enumerate(self.spsessions):
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (self.exp_tn[i], self.sp_name[i]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                count = response.count("Up -")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == self.exp_tn[i]:
                    break
                time.sleep(10)
            assert_equal(count, self.exp_tn[i])

    def test_BGP_Bug_Fixed_51825(self):
        skip_tc = str(self.vxoa_init).startswith('8.1.7') or str(self.vxoa_init).startswith('8.1.9')
        if not skip_tc:
            self.step.genInfo("This test case was trying to verify subnet sharing between 8.1.7.n and 8.1.9.n;")
        else:
            if str(self.vxoa_init).startswith('8.1.7'):
                # dc 817n vx s2 819n
                self.__updateApplianceByCLI(1, self.vxoa_819n, self.image_819n, 1)
            else:
                # dc 819n vx s2 817n
                self.__updateApplianceByCLI(1, self.vxoa_817n, self.image_817n, 1)

            self.step.genStep("Enable Subnet Sharing")
            self.__configSubnetSharedOnSP()

            self.step.genStep("Create Tunnels")
            self.__configTunnels()

            for num, name in enumerate(self.vrs_name):
                self.step.genStep("Configure BGP on %s" % name)
                configVRBGPEnhanced(self.vrs[num]['vr_sess'], self.bgp_on_vr[str(num)])

                self.step.genStep("Config a static routes %s on %s" % (self.bgp_on_vr[str(num)]['subnet'], name))
                route_ip = self.bgp_on_vr[str(num)]['subnet'][0]
                route_nh = self.bgp_on_vr[str(num)]['subnet'][1]
                configVRRoutes(self.vrs[num]['vr_sess'], route_ip, route_nh)

            self.step.genStep("Configure BGP on %s" % self.sp_name[0])
            self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc)

            self.step.genStep("Configure BGP on %s" % self.sp_name[1])
            self.BGPCli.configBGP(1, self.spsessions[1], self.bgp_config[1], self.bgp_nbr_on_s2)

            for num, nbr in enumerate(self.bgp_nbr_on_dc):
                self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
                assert_true(ret)

            for num, nbr in enumerate(self.bgp_nbr_on_s2):
                self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[1], nbr[0], self.expected_state)
                assert_true(ret)

            self.step.genStep("Verify subnet sharing works in mix environment of vxoa 8.1.9.n and 8.1.7.n")
            if str(self.vxoa_init).startswith('8.1.7'):
                # dc 817n vx s2 819n
                self.step.genStep("dc verify bgp routes subnet learned from s2 contain communities and asn info")
                self.__verifyBGPLearnedRoutes(0, self.s2_wan0)
            else:
                # dc 819n vx s2 817n
                self.step.genStep("s2 verify bgp routes subnet learned from dc contain communities and asn info")
                self.__verifyBGPLearnedRoutes(1, self.dc_wan0)

    def __verifyBGPLearnedRoutes(self, sp=0, remote_ip=''):
        self.step.genStep("Run 'sh subnet learned' to verify BGP-Learned Routes on appliance %s" % self.sp_name[sp])
        # LRN_SPS,<redacted-ip>,LRN_BGP/BR
        cmd_1 = "sc sh subnet bgp | grep 'LRN_SPS,%s,LRN_BGP/BR' | wc -l" % remote_ip
        cmd_2 = "sc sh subnet bgp | grep 'LRN_SPS,%s,LRN_BGP/BR'" % remote_ip
        output_1 = 0
        output_2 = ''
        applianceCliToShell(self.spsessions[sp])
        for num in range(1, 21):
            output_1 = self.spsessions[sp].execute(cmd_1, timeout=60)
            if int(output_1) >= 1:
                output_2 = self.spsessions[sp].execute(cmd_2, timeout=60)
                break
            else:
                time.sleep(10)
        applianceShellToCli(self.spsessions[sp])
        assert_true(int(output_1) >= 1)

        row_1 = output_2.splitlines()[0]
        rows = [_f for _f in row_1.strip().replace(' ,', ',').split() if _f]
        self.step.genInfo(rows)
        sp_idx = 0 if sp == 1 else 1
        # communities: 1:11,2:22,3:33
        assert_true(str(self.bgp_on_vr[str(sp_idx)]['route-map'][0][1]).replace(' ', ',') in rows[4])
        # as-path: 400,500,600
        assert_true(str(self.bgp_on_vr[str(sp_idx)]['route-map'][0][2]).replace(' ', ',') in rows[5])

    def __updateApplianceByCLI(self, sp, vxoa_version, vxoa_image, empty_db=0):
        self.__installAppliance(sp, vxoa_version, vxoa_image, empty_db)
        self.__switchPartition(sp, vxoa_version)
        self.__rebootAppliance(sp, empty_db)
        self.__reconfigAppliance(sp, vxoa_version)
        self.__verifyBootPartition(sp, vxoa_version)
        self.__configOrchIP(sp)

    def __installAppliance(self, sp, vxoa_version, vxoa_image, empty_db):
        self.step.genStep("Install VXOA %s appliance on %s" % (vxoa_version, self.sp_name[sp]))
        self.step.genStep('Install image: %s' % vxoa_image)
        cliCmd = 'image install {}'.format(vxoa_image)
        cliRet = self.spsessions[sp].execute(cliCmd)
        if "in progress" in cliRet:
            self.step.genStep('Download/Install is in progress')

        self.step.genStep("Wait 15 seconds to check if download is happening")
        time.sleep(15)
        for num in range(1, 50):
            self.step.genStep('Download status check attempt {0}/50'.format(num))
            output = self.spsessions[sp].execute('show image status')
            percent_complete = int(re.findall(r'Percent complete:\s*([\d+]*)', output, re.M)[0])
            if percent_complete >= 95:
                self.step.genStep('Download done')
                break
            else:
                self.step.genStep('Sleep 15 seconds and check again')
                time.sleep(15)
        self.step.genStep('Wait 60 seconds for installing new image')
        time.sleep(60)
        self.step.genStep("Get appliance %s installed system images and boot parameters" % self.sp_name[sp])
        boot_var_s2 = self.BGPCli.getBootVar(self.spsessions[sp])
        self.step.genStep("Verify appliance version %s has been installed" % vxoa_version)
        assert_true(vxoa_version in boot_var_s2['partition'])

    def __switchPartition(self, sp, vxoa_version):
        boot_var = self.BGPCli.getBootVar(self.spsessions[sp])
        if boot_var['partition'][0] == vxoa_version:
            next_boot = 1
        else:
            next_boot = 2
        self.step.genInfo("Switch appliance to boot from partition: %s, vxoa: %s" % (next_boot, vxoa_version))
        self.spsessions[sp].execute('boot system %d' % next_boot)

    def __rebootAppliance(self, sp, empty_db=0):
        if empty_db == 1:
            try:
                self.spsessions[sp].execute('reboot empty-db')
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
        else:
            self.spsessions[sp].execute('write memory', timeout=60)
            self.spsessions[sp].execute('reboot', timeout=60)
        session.waitForAppliancesToReboot([self.spsessions[sp]], final_wait=90)
        self.step.genStep("Regain appliance session")
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def __reconfigAppliance(self, sp, vxoa_version):
        self.step.genStep("Appliance become server mode after reboot empty db, need to config again")
        init_script = self.sps[sp]['init_script'].split('\r\n')
        self.step.genStep("Config appliance MAC, interface and license")
        mac_cmd = [x for x in init_script if 'mac address' in x or 'internal' in x or 'create interface' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), mac_cmd))
        self.step.genStep("Reboot appliance after configured MAC")
        self.__rebootAppliance(sp)
        self.step.genStep("Config appliance other settings")
        non_mac_cmd = [x for x in init_script if 'mac address' not in x and 'internal' not in x and 'create interface' not in x]
        list(map(lambda x: self.spsessions[sp].execute(x), non_mac_cmd))
        self.step.genStep("Reboot appliance after configured Other settings")
        self.__rebootAppliance(sp)

    def __verifyBootPartition(self, sp, vxoa_version):
        ret = getApplianceVersion(self.spsessions[sp], 'full')
        self.step.genStep("Current VXOA version: %s, expected: %s" % (ret, vxoa_version))
        assert_equal(ret.strip(), vxoa_version)

    def __configOrchIP(self, sp):
        self.step.genStep("Set Orchestrator ip address")
        gms_json = {
            (lab_credentials.get('ip_0560')): {
                "self": (lab_credentials.get('ip_0560')),
                "ssl_enabled": True,
                "keepalive_count": 1,
                "port": 443
            }
        }
        ret = appliancePostBySp(RestURL.GMS_REACHABILITY, gms_json, self.sps[sp])
        self.step.genInfo(ret)

    def __after(self):
        sp_ver = getApplianceVersion(self.spsessions[1], 'full')
        if sp_ver != self.vxoa_init:
            self.__updateApplianceByCLI(1, self.vxoa_init, self.image_init, 1)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep("Delete all exist tunnels")
            # deleteTunnel(self.spsessions, wait_time=15)

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.__after()

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)