import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import appliancehelper


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp,
    pytest.mark.networking_bgp_feature_interaction,
    pytest.mark.TestVerifyBGPConfigIsIntactAfterUpgrade,
    pytest.mark.skip()
]
class TestVerifyBGPConfigIsIntactAfterUpgrade(TestCase):
    """
    vxoa-4498:configure_bgp_peer_then_upgrade_and_verify_bgp_config_is_intact

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['DC-ECV']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['VR1-DC','VR2-DC','VR3-DC','VR4-DC']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp_wan0 = self.tb_params['dc-ecv-wan0-ip']
        self.sp_lan0 = self.tb_params['dc-ecv-lan0-ip']
        self.sp_wan1 = self.tb_params['dc-ecv-wan1-ip']
        self.sp_lan1 = self.tb_params['dc-ecv-lan1-ip']
        self.vr1_g2 = self.tb_params['VR1-G2']
        self.vr2_g2 = self.tb_params['VR2-G2']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr4_g1 = self.tb_params['VR4-G1']
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        # BGP config on ECV
        self.bgp_enable = 'enable'
        self.bgp_asn = 100
        self.bgp_router_ip = self.sp_wan0
        self.bgp_redistribute = 'enable'
        # BGP config
        self.bgp_config = [
            [self.bgp_enable, self.bgp_asn, self.bgp_router_ip, self.bgp_redistribute]
        ]
        # PE-router on wan0
        self.vr1_ip = self.vr1_g2
        self.vr1_asn = 101
        self.vr1_import = 'enable'
        self.vr1_metric = 0
        self.vr1_type = 'Branch'
        self.vr1_export = 4294967295
        self.vr1_pwd = genRandomChar("alphabet", 8)
        # PE-router on wan1
        self.vr2_ip = self.vr2_g2
        self.vr2_asn = 102
        self.vr2_import = 'enable'
        self.vr2_metric = 0
        self.vr2_type = 'Branch-transit'
        self.vr2_export = 4294967295
        self.vr2_pwd = genRandomChar("alphabet", 8)
        # Branch on lan0
        self.vr3_ip = self.vr3_g1
        self.vr3_asn = 103
        self.vr3_import = 'enable'
        self.vr3_metric = 0
        self.vr3_type = 'PE-router'
        self.vr3_export = 4294967295
        self.vr3_pwd = genRandomChar("alphabet", 8)
        # Branch-transit on lan1
        self.vr4_ip = self.vr4_g1
        self.vr4_asn = 104
        self.vr4_import = 'enable'
        self.vr4_metric = 0
        self.vr4_type = 'PE-router'
        self.vr4_export = 4294967295
        self.vr4_pwd = genRandomChar("alphabet", 8)
        # BGP Peers
        self.bgp_nbr_on_dc_ecv = [
            [self.vr1_ip, self.vr1_asn, self.vr1_import, self.vr1_metric, self.vr1_type, self.vr1_export, self.vr1_pwd],
            [self.vr2_ip, self.vr2_asn, self.vr2_import, self.vr2_metric, self.vr2_type, self.vr2_export, self.vr2_pwd],
            [self.vr3_ip, self.vr3_asn, self.vr3_import, self.vr3_metric, self.vr3_type, self.vr3_export, self.vr3_pwd],
            [self.vr4_ip, self.vr4_asn, self.vr4_import, self.vr4_metric, self.vr4_type, self.vr4_export, self.vr4_pwd]
        ]
        # BGP config on VR
        self.vr_bgp_redistribute = ['static']
        self.bgp_on_vr = [
            [self.vr1_asn, self.sp_wan0, self.bgp_asn, self.vr1_pwd, self.vr_bgp_redistribute],
            [self.vr2_asn, self.sp_wan1, self.bgp_asn, self.vr2_pwd, self.vr_bgp_redistribute],
            [self.vr3_asn, self.sp_lan0, self.bgp_asn, self.vr3_pwd, self.vr_bgp_redistribute],
            [self.vr4_asn, self.sp_lan1, self.bgp_asn, self.vr4_pwd, self.vr_bgp_redistribute]
        ]
        # Expected BGP Peer state
        self.expected_state = 'Established'
        # Appliance current version
        self.step.genStep("Get appliance current version")
        self.sp_version = getApplianceVersion(self.spsessions[0], 'full')

        # TODO: need to update the available VXOA branches accordingly
        self.vxoa_available = {
            # current branch: downgrade to which branch
            '8.1.7': (lab_credentials.get('ip_0350')),
            '8.1.9': '8.1.7',
            '8.2': '8.1.9',
            '8.3': '8.2',
            '0.0': '8.3'
        }
        self.step.genInfo("vxoa_available: %s" % self.vxoa_available)
        self.vxoa_init = getApplianceVersion(self.spsessions[0], 'full')
        self.step.genInfo("vxoa_init: %s" % self.vxoa_init)
        vxoa_branch = str(self.vxoa_init).split('_')[0]
        for key in self.vxoa_available:
            if str(self.vxoa_init).startswith(key):
                vxoa_branch = self.vxoa_available[str(key)]
                break
        self.step.genStep("Get 5 valid images version for the vxoa_branch: %s" % vxoa_branch)

        vxoa_list = getImages(vxoa_branch, 5)
        self.step.genInfo("vxoa_list: %s" % vxoa_list)
        vxoa_boot_var = self.BGPCli.getBootVar(self.spsessions[0])
        self.step.genInfo("vxoa_boot_var: %s" % vxoa_boot_var)

        # install Previous VXOA version
        self.pr_version = [x for x in vxoa_list if x not in vxoa_boot_var['partition']][0]
        self.pr_image = "http://hq-img-srv/builds/latest/image-%s.img" % self.pr_version
        self.step.genInfo("We will first install Previous VXOA version: %s" % self.pr_version)

        # upgrade to next VXOA version
        self.nx_version = self.sp_version
        self.nx_image = "http://hq-img-srv/builds/latest/image-%s.img" % self.nx_version
        self.step.genInfo("And then upgrade to next VXOA version: %s" % self.nx_version)

        self.step.genStep('Get Orchestrator servers that have access to this appliance')
        self.gms_config = applianceGet(RestURL.GMS_REACHABILITY)
        self.step.genInfo("gms: %s" % self.gms_config)
        self.step.genStep('Remove appliance from gms otherwise will affect the test result by gms apply settings')
        ret = appliancePost(RestURL.GMS_REACHABILITY, {})
        self.step.genInfo(ret)
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def test_VerifyBGPConfigIsIntactAfterUpgrade(self):
        self.step.genStep("Install appliance with VXOA %s" % self.pr_version)
        self.__updateApplianceByCLI(self.spsessions[0], self.pr_version, self.pr_image)

        # NO NEED to config bgp unless no bgp config
        self.vrs = createSpecificVRInfo(self.vrs_name)
        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Configure BGP on %s" % name)
            configVRBGP(self.vrs[num]['vr_sess'], self.bgp_on_vr[num])

        self.step.genStep("Configure BGP Branch on lan0 & Branch-transit on wan0 on DC-ECV")
        self.BGPCli.configBGP(0, self.spsessions[0], self.bgp_config[0], self.bgp_nbr_on_dc_ecv)

        for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
            self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
            assert_true(ret)

        self.step.genStep("Get BGP Config")
        bgp_cfg_old = sorted(self.BGPCli.getBGPConfig(self.spsessions[0]))
        self.step.genInfo("BGP Old Config: %s" % bgp_cfg_old)

        self.step.genStep("Install appliance with VXOA %s" % self.nx_version)
        self.__updateApplianceByCLI(self.spsessions[0], self.nx_version, self.nx_image)

        self.step.genStep("Get BGP Config")
        bgp_cfg_new = sorted(self.BGPCli.getBGPConfig(self.spsessions[0]))
        self.step.genInfo("BGP New Config: %s" % bgp_cfg_new)

        self.step.genStep("Verify BGP Config is intact after upgrade")
        #assert_equal(bgp_cfg_old, bgp_cfg_new)
        self.step.genInfo('BGP Old Config: %s' % bgp_cfg_old)
        self.step.genInfo('BGP New Config: %s' % bgp_cfg_new)
        # for num, nbr in enumerate(self.bgp_nbr_on_dc_ecv):
        #     self.step.genStep("Verify BGP Peer [%s] state should be [%s]" % (nbr[0], self.expected_state))
        #     ret = self.BGPCli.verifyBGPPeerState(self.spsessions[0], nbr[0], self.expected_state)
        #     assert_true(ret)
        is_intact = True
        for item in bgp_cfg_old:
            # bgp config should be intact, just check rows contain: asn, router-id, remote-as
            if 'asn' in item or 'router-id' in item or 'remote-as' in item:
                if item not in bgp_cfg_new:
                    is_intact = False
        assert_true(is_intact == True)

    def __updateApplianceByCLI(self, sp_session, vxoa_version, vxoa_image):
        self.step.genStep("Install with image: %s" % vxoa_image)
        sp_session.execute('wr m')

        cliRet = sp_session.execute('image install {}'.format(vxoa_image))
        if "in progress" in cliRet:
            self.step.genStep("Download/Install is in progress")

        self.step.genStep("Wait 15 seconds to check if download is happening")
        time.sleep(15)
        for num in range(1, 50):
            self.step.genStep('Download status check attempt {0}/50'.format(num))
            output = sp_session.execute('show image status')
            percent_complete = int(re.findall(r'Percent complete:\s*([\d+]*)', output, re.M)[0])
            if percent_complete >= 95:
                self.step.genStep('Download done')
                break
            self.step.genStep('Sleep 15 seconds and check again')
            time.sleep(15)

        self.step.genStep("Wait 60 seconds for installing new image")
        time.sleep(60)

        self.step.genStep("Switch Partition and reboot appliance")
        self.__switchPartition(0, vxoa_version)
        self.__rebootAppliance(0)

        self.step.genStep("Verify current appliance version is %s" % vxoa_version)
        current_version = getApplianceVersion(self.spsessions[0], 'full')
        assert_equal(current_version.strip(), vxoa_version)

    def __switchPartition(self, sp, next_version):
        boot_var = self.BGPCli.getBootVar(self.spsessions[sp])
        if next_version:
            if boot_var['partition'][0] == next_version:
                next_boot = 1
            else:
                next_boot = 2
            self.step.genInfo("Switch appliance to boot from partition: %s, vxoa: %s" % (next_boot, next_version))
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
        self.step.genStep("Regain appliances session")
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Switch Partition and reboot appliance")
            self.__switchPartition(0, self.sp_version)
            self.__rebootAppliance(0)

            self.step.genStep('Restore Orchestrator servers that have access to this appliance')
            gms_json = {}
            for gms in self.gms_config:
                gms_json[str(gms)] = {
                    "self": "%s" % gms,
                    "ssl_enabled": True,
                    "keepalive_count": 0,
                    "port": 443
                }
            ret = appliancePost(RestURL.GMS_REACHABILITY, gms_json)
            self.step.genInfo(ret)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)