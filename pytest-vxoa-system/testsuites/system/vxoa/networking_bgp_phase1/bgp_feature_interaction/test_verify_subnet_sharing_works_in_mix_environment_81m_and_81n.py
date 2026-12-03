import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from unittest.case import SkipTest

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_feature_interaction,
    pytest.mark.TestVerifySubnetSharingWorksInMixVersion81mAnd81n
]
class TestVerifySubnetSharingWorksInMixVersion81mAnd81n(TestCase):
    """
    vxoa-4501:verify_subnet_sharing_works_in_mix_environment_81m_and_81n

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
        self.beyond_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))
        # VRs
        self.vrs_name = ['VR2-DC', 'VR3-DC', 'VR4-DC', 'VR7-Site2', 'VR8-Site2']
        # VRs will lost connection during appliance install and reboot, MUST get session after appliance reboot.
        #self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.dc_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.dc_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.dc_wan1 = self.tb_params['dc-ecv-wan1-ip']
        self.dc_lan1 = self.tb_params['dc-ecv-lan1-ip']
        self.s2_wan0 = self.tb_params['site2-ecv-wan0-ip']
        self.s2_wan1 = self.tb_params['site2-ecv-wan1-ip']
        self.s2_lan0 = self.tb_params['site2-ecv-lan0-ip']
        self.vr1_g2 = self.tb_params['VR1-G2']
        self.vr2_g2 = self.tb_params['VR2-G2']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr4_g1 = self.tb_params['VR4-G1']
        self.vr6_g2 = self.tb_params['VR6-G2']
        self.vr7_g2 = self.tb_params['VR7-G2']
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
        # PE-router on wan1
        self.vr2_ip = self.vr2_g2
        self.vr2_asn = 102
        self.vr2_import = 'enable'
        self.vr2_metric = 0
        self.vr2_type = 'PE-router'
        self.vr2_export = 4294967295
        # Branch on lan0
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'Branch'
        self.vr3_export = 4294967295
        # Branch-transit on lan1
        self.vr4_ip = self.vr4_g1
        self.vr4_asn = 104
        self.vr4_import = 'enable'
        self.vr4_metric = 0
        self.vr4_type = 'Branch-transit'
        self.vr4_export = 4294967295
        # Branch-transit lan0
        self.vr7_ip = self.vr7_g2
        self.vr7_asn = 207
        self.vr7_import = 'enable'
        self.vr7_metric = 0
        self.vr7_type = 'PE-router'
        self.vr7_export = 4294967295
        # Branch-transit lan0
        self.vr8_ip = self.vr8_g1
        self.vr8_asn = 208
        self.vr8_import = 'enable'
        self.vr8_metric = 0
        self.vr8_type = 'Branch'
        self.vr8_export = 4294967295

        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr2_ip, self.vr2_asn, self.vr2_import, self.vr2_metric, self.vr2_type, self.vr2_export, self.bgp_pwd],
            [self.vr3_ip, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.bgp_pwd],
            [self.vr4_ip, self.vr4_asn, self.vr4_import, self.vr4_metric, self.vr4_type, self.vr4_export, self.bgp_pwd]
        ]
        self.bgp_nbr_on_s2_ecv = [
            [self.vr7_ip, self.vr7_asn, self.vr7_import, self.vr7_metric, self.vr7_type, self.vr7_export, self.bgp_pwd],
            [self.vr8_ip, self.vr8_asn, self.vr8_import, self.vr8_metric, self.vr8_type, self.vr8_export, self.bgp_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [
            [self.vr2_asn, self.dc_wan1, self.bgp_asn_dc, self.bgp_pwd, self.vr_bgp_redistribute],
            [self.vr3_asn, self.dc_lan0, self.bgp_asn_dc, self.bgp_pwd, self.vr_bgp_redistribute],
            [self.vr4_asn, self.dc_lan1, self.bgp_asn_dc, self.bgp_pwd, self.vr_bgp_redistribute],
            [self.vr7_asn, self.s2_wan1, self.bgp_asn_s2, self.bgp_pwd, self.vr_bgp_redistribute],
            [self.vr8_asn, self.s2_lan0, self.bgp_asn_s2, self.bgp_pwd, self.vr_bgp_redistribute]
        ]
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # Create tunnel between DC-ECV and Site2-ECV and Site2-ECV2
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['dc_s2', self.dc_wan0, self.s2_wan0, 0],
            ['s2_dc', self.s2_wan0, self.dc_wan0, 1]
        ]
        # Verify tunnels count
        self.exp_tn = [1, 1]

        # Appliance current version
        self.step.genStep("Get appliance current version")
        self.init_dc = getApplianceVersion(self.spsessions[0], 'first_3d_int')
        # Full SP version
        self.vxoa_dc = getApplianceVersion(self.spsessions[0], 'full')
        self.vxoa_s2 = getApplianceVersion(self.spsessions[1], 'full')
        self.image_81n = "http://hq-img-srv/builds/latest/image-%s.img" % self.vxoa_dc
        self.step.genInfo("DC-ECV: %s, Site2-ECV: %s" % (self.vxoa_dc, self.vxoa_s2))
        self.vxoa_81m = (lab_credentials.get('ip_0351') + "_77387")
        self.image_81m = ("http://hq-img-srv/builds/releases/" + lab_credentials.get('ip_0351') + "_77387/image-" + lab_credentials.get('ip_0351') + "_77387.zip")
        self.step.genInfo("Get 8.1 branch, vxoa_81m: %s, image_81m: %s" % (self.vxoa_81m, self.image_81m))
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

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
                count = response.count("Up -")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == self.exp_tn[i]:
                    break
                time.sleep(10)
            assert_equal(count, self.exp_tn[i])

    def test_VerifySubnetSharingWorksInMixVersion81mAnd81n(self):
        if self.beyond_821x:
            self.step.genInfo(("This test case does not support VXOA " + lab_credentials.get('ip_0368') + "+"))
        else:
            self.__updateApplianceByCLI(1, self.vxoa_81m, self.image_81m, 1)

            self.step.genStep("Enable Subnet Sharing")
            self.__configSubnetSharing('enable')

            self.step.genStep("Create Tunnels")
            self.__configTunnels()

            self.step.genStep("VRs might lost connection, MUST get session after appliance reboot.")
            self.vrs = createSpecificVRInfo(self.vrs_name)

            for num, name in enumerate(self.vrs_name):
                self.step.genStep("Configure BGP on %s" % name)
                configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

            self.step.genStep("Configure BGP on %s" % self.sp_name[0])
            self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

            self.step.genStep("Configure BGP on %s" % self.sp_name[1])
            self.BGPCli.configBGP(1, self.spsessions[1], self.bgp_config[1], self.bgp_nbr_on_s2_ecv)

            for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
                self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
                assert_true(ret)

            for num, nbr in enumerate(self.bgp_nbr_on_s2_ecv):
                self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
                ret = self.BGPCli.verifyBGPPeerState(self.spsessions[1], nbr[0], self.expected_state)
                assert_true(ret)

            self.step.genStep("Verify subnet sharing works in mix environment of vxoa 81m and 81n")

            self.step.genStep("Verify subnet imported from BGP peers should be shared to 8.1.m appliance.")

            self.step.genStep("Site2-ECV 'show subnet learned' will learn all DC-ECV subnet Except:\
                               BGP subnet learned from 'BGP-PE' peers VR2, Because:\
                               Subnet sharing only share Remote BGP and Remote BGP branch-transit peer")
            subnet_shared_to_s2 = []
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
            dc_subnet = self.BGPCli.getMaxSubnet(self.spsessions[0], 'dump')
            self.step.genInfo("dc_subnet: %s" % dc_subnet)
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[1], self.tunnels[1][0])
            s2_subnet = self.BGPCli.getSubnet(self.spsessions[1])
            self.step.genInfo("s2_subnet: %s" % s2_subnet)
            from_s2 = 'learned from %s' % self.s2_wan0
            usr_s2 = 'LRN_SPS,%s' % self.s2_wan0
            for num, row in enumerate(dc_subnet):
                row_str = row.strip()
                # line starts with digit is route
                is_route = row_str[:1].isdigit()
                if is_route:
                    # row contains keyword ADV,
                    is_adv = 'ADV,' in row_str
                    # row does not contain keyword flags:DOWN
                    is_state_up = 'flags:DOWN' not in row_str
                    # row does not contain keyword LRN_BGP/PE
                    is_non_pe = 'LRN_BGP/PE' not in row_str
                    # skip row subnet shared from remote sp itself
                    is_skip_shared = usr_s2 not in row_str and from_s2 not in row_str
                    if is_adv and is_state_up and is_non_pe and is_skip_shared:
                        sn = row_str.split(' ')
                        subnet_shared_to_s2.append(sn[0].strip())
            self.step.genInfo("subnet_shared_to_s2: %s" % subnet_shared_to_s2)
            subnet_shared_checked_1 = True
            for route in subnet_shared_to_s2:
                if route not in s2_subnet:
                    subnet_shared_checked_1 = False
            assert_true(subnet_shared_checked_1)

            self.step.genStep("BGP-Learned(PE) from VR2 should NOT subnet shared Site2-ECV")
            s2_subnet_learned = self.BGPCli.getSubnet(self.spsessions[1], 'learned')
            self.step.genInfo("s2_subnet_learned: %s" % s2_subnet_learned)
            vr2_imported = self.BGPCli.getImportSubnet(self.spsessions[0], self.vr2_g2)
            self.step.genInfo("vr2_imported: %s" % vr2_imported)
            subnet_shared_checked_2 = True
            for route in vr2_imported:
                if route in s2_subnet_learned:
                    subnet_shared_checked_2 = False
            assert_true(subnet_shared_checked_2)

            self.step.genStep("DC-ECV 'show subnet learned' will learn all Site2-ECV subnet Except:\
                               BGP subnet learned from 'BGP-PE' peer VR7, Because:\
                               Subnet sharing only share Remote BGP and Remote BGP branch-transit peer")

            subnet_shared_to_dc = []
            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[1], self.tunnels[1][0])
            s2_subnet = self.BGPCli.getMaxSubnet(self.spsessions[1], 'dump')
            self.step.genInfo("s2_subnet: %s" % s2_subnet)

            self.BGPCli.waitUntilTunnelStateToBe(self.spsessions[0], self.tunnels[0][0])
            dc_subnet = self.BGPCli.getSubnet(self.spsessions[0])
            self.step.genInfo("dc_subnet: %s" % dc_subnet)
            from_dc = 'learned from %s' % self.dc_wan0
            usr_dc = 'LRN_SPS,%s' % self.dc_wan0
            for num, row in enumerate(s2_subnet):
                row_str = row.strip()
                # row starts with digit is route
                is_route = row_str[:1].isdigit()
                if is_route:
                    # row contains keyword ADV,
                    is_adv = 'ADV,' in row_str
                    # row does not contain keyword flags:DOWN
                    is_state_up = 'flags:DOWN' not in row_str
                    # row does not contain keyword LRN_BGP/PE
                    is_non_pe = 'LRN_BGP/PE' not in row_str
                    # skip row subnet shared from remote sp itself
                    is_skip_shared = usr_dc not in row_str and from_dc not in row_str
                    if is_adv and is_state_up and is_non_pe and is_skip_shared:
                        sn = row_str.split(' ')
                        subnet_shared_to_dc.append(sn[0].strip())
            self.step.genInfo("subnet_shared_to_dc: %s" % subnet_shared_to_dc)
            subnet_shared_checked_3 = True
            for route in subnet_shared_to_dc:
                if route not in dc_subnet:
                    subnet_shared_checked_3 = False
            assert_true(subnet_shared_checked_3)

            self.step.genStep("BGP-Learned(PE) from VR7 should NOT subnet shared DC-ECV")
            dc_subnet_learned = self.BGPCli.getSubnet(self.spsessions[0], 'learned')
            self.step.genInfo("dc_subnet_learned: %s" % dc_subnet_learned)
            vr7_imported = self.BGPCli.getImportSubnet(self.spsessions[1], self.vr7_g2)
            self.step.genInfo("vr7_imported: %s" % vr7_imported)
            subnet_shared_checked_4 = True
            for route in vr7_imported:
                if route in dc_subnet_learned:
                    subnet_shared_checked_4 = False
            assert_true(subnet_shared_checked_4)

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
        if sp_ver != self.vxoa_dc:
            self.__updateApplianceByCLI(1, self.vxoa_dc, self.image_81n, 1)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep("Delete all exist tunnels")
            deleteTunnel(self.spsessions, wait_time=15)

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.__after()

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)