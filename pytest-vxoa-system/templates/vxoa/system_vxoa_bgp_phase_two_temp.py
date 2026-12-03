import lab_credentials
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.cli_dependency import *
from api.common.vrcli import *
import re
import time


class SystemVxoaBGPPhaseTwoTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1.Config BGP on VRs(config special static subnet if have any)
    2.Config BGP on SPs
    3.Config special user subnet if have any
    4.Enable subnet sharing and BGP redistribute
    5.Wait time for BGP exchange info
    6.Verify BGP/Peers status
    7.Verify BGP Advertise
    8.Modify BGP Configuration
    9.Verify BGP Behavior

    author: jhuang
    """

    # Overload the 'init' method to initialize variables
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        # Variables
        self.ecva_wan0 = self.tb_params['ecva-wan0-ip']
        self.ecva_lan0 = self.tb_params['ecva-lan0-ip']
        self.ecva_wan1 = self.tb_params['ecva-wan1-ip']
        self.ecva_lan1 = self.tb_params['ecva-lan1-ip']

        self.ecvb_wan0 = self.tb_params['ecvb-wan0-ip']
        self.ecvb_lan0 = self.tb_params['ecvb-lan0-ip']
        self.ecvb_lan1 = self.tb_params['ecvb-lan1-ip']

        self.ecvc_wan0 = self.tb_params['ecvc-wan0-ip']
        self.ecvc_lan0 = self.tb_params['ecvc-lan0-ip']
        self.ecvc_wan1 = self.tb_params['ecvc-wan1-ip']

        self.ecvd_wan0 = self.tb_params['ecvd-wan0-ip']
        self.ecvd_lan0 = self.tb_params['ecvd-lan0-ip']
        self.ecvd_wan1 = self.tb_params['ecvd-wan1-ip']

        self.ecve_wan0 = self.tb_params['ecve-wan0-ip']
        self.ecve_lan0 = self.tb_params['ecve-lan0-ip']
        self.ecve_vn30 = self.tb_params['ecve-vlan30-ip']

        self.ecvf_bvi0 = self.tb_params['ecvf-bvi0-ip']
        self.ecvf_bvi1 = self.tb_params['ecvf-bvi1-ip']

        self.vr1_g2 = self.tb_params['VR1-G2']
        self.vr2_g2 = self.tb_params['VR2-G2']
        self.vr3_g1 = self.tb_params['VR3-G1']
        self.vr4_g1 = self.tb_params['VR4-G1']

        self.vr5_g2 = self.tb_params['VR5-G2']
        self.vr6_g1 = self.tb_params['VR6-G1']

        self.vr7_g2 = self.tb_params['VR7-G2']
        self.vr8_g2 = self.tb_params['VR8-G2']
        self.vr9_g1 = self.tb_params['VR9-G1']

        self.vr10_g2 = self.tb_params['VR10-G2']
        self.vr11_g2 = self.tb_params['VR11-G2']
        self.vr11_v3 = self.tb_params['VR11-G2.30']

        self.vr12_g2 = self.tb_params['VR12-G2']
        self.vr13_g2 = self.tb_params['VR13-G2']
        self.vr14_g1 = self.tb_params['VR14-G1']
        # SPs
        self.sp_names = []
        self.sps = []
        # VRs
        self.vr_names = []
        # TGs
        self.tg_names = []
        # Tunnels
        self.tunnels = []
        self.tunnels_count = []
        # BGP-Phase: BGP-Phase1=0, BGP-Phase2=1, BGP-Phase3=2
        self.bgp_phase = 1
        self.bgp_enable = 'enable'
        self.bgp_asn = [100, 200, 300, 310, 400, 500]
        self.router_id = [
            self.ecva_wan0,
            self.ecvb_wan0,
            self.ecvc_wan0,
            self.ecvd_wan0,
            self.ecve_wan0,
            self.ecvf_bvi0
        ]
        self.bgp_redistribute = 'enable'
        self.nbr_states = ['Idle', 'Connect', 'Active', 'OpenSent', 'OpenConfirm', 'Established']
        self.nbr_asn = [1000, 101, 102, 103, 104, 201, 202, 321, 322, 323, 401, 402, 501, 502, 503]
        self.bgp_import = 'enable'
        self.bgp_br = 'branch'
        self.bgp_tr = 'branch-transit'
        self.bgp_pe = 'pe-router'
        self.bgp_admin = 'enable'
        self.bgp_pref = [100] + random.sample(range(0, 4294967295 + 1), 10)
        # outbound med, range: 0 ~ 999999999, normally we set med in range: 1 ~ 9999
        self.bgp_med = [70] + random.sample(range(1, 9999 + 1), 10)
        # inbound med, range: 0 ~ 999999999, normally we set med in range: 1 ~ 9999
        self.bgp_inbound_med = [0] + random.sample(range(1, 9999 + 1), 10)
        self.as_path = [0] + random.sample(list(range(0, 10 + 1)), 10)
        # bgp metric, range: 0 ~ 999999999, normally we set metric in range: 1 ~ 9999
        self.bgp_metric = [0] + random.sample(range(1, 9999 + 1), 10)
        self.sp_bgp_ka = 30
        self.sp_bgp_ht = 90
        # export_map value by default, Branch=127, Branch-transit=47, PE-router=13
        self.bgp_map = [127, 47, 13]
        self.bgp_pwd = genRandomChar('alphabet', 8)
        # VRs BGP Variables
        self.vr_bgp_pref = [100, 111, 112, 113, 114, 221, 222, 331, 332, 333, 441, 442, 551, 552, 553]
        self.vr_bgp_med = [ 70,  70,  70,  70,  70,  70,  70,  70,  70,  70,  70,  70,  70,  70,  70]
        self.vr_bgp_weight = random.sample(list(range(0, 65535 + 1)), 14)
        self.vr_bgp_adv = ['static']
        self.vr_bgp_ka = 60
        self.vr_bgp_ht = 180
        # cfg: [bgp_enable, asn, router_id, bgp_redistribute]
        # nbr: [nbr_ip, asn, import, med, type, export_map, pwd, admin_status, local_pref, as_prepend_cnt, ka, hold]
        # subnet: special user_subnet use to check and verify bgp export-map 1
        # do NOT use 10.0.X.X because VR already contain: <redacted-ip>/8 is variably subnetted, 16 subnets, 4 masks
        self.user_subnet_on_sp = [
            [(lab_credentials.get('ip_2441') + '/32')],
            [(lab_credentials.get('ip_2442') + '/32')],
            [(lab_credentials.get('ip_2443') + '/32')],
            [(lab_credentials.get('ip_2444') + '/32')],
            [(lab_credentials.get('ip_2445') + '/32')],
            [(lab_credentials.get('ip_2446') + '/32')]
        ]
        self.bgp_on_sp = {}
        # neighbor: [neighbor_ip, remote-as, pwd, ka, hold, weight]
        # vr static subnet is use to check and verify bgp route adv by which neighbor
        self.user_subnet_on_vr = [
            (lab_credentials.get('ip_2719')),
            (lab_credentials.get('ip_2691')),(lab_credentials.get('ip_2714')),(lab_credentials.get('ip_2732')),(lab_credentials.get('ip_2791')),
            (lab_credentials.get('ip_2824')),(lab_credentials.get('ip_2846')),
            (lab_credentials.get('ip_2962')),(lab_credentials.get('ip_2970')),(lab_credentials.get('ip_3091')),
            (lab_credentials.get('ip_2683')),(lab_credentials.get('ip_2687')),
            (lab_credentials.get('ip_2695')),(lab_credentials.get('ip_2698')),(lab_credentials.get('ip_2700'))
        ]
        self.subnet_on_vr_gw = {
            'sqabgp3-VR1': (lab_credentials.get('ip_1247')),
            'sqabgp3-VR2': (lab_credentials.get('ip_1247')),
            'sqabgp3-VR3': (lab_credentials.get('ip_1241')),
            'sqabgp3-VR4': (lab_credentials.get('ip_1241')),

            'sqabgp3-VR5': (lab_credentials.get('ip_1280')),
            'sqabgp3-VR6': (lab_credentials.get('ip_1259')),

            'sqabgp3-VR7': (lab_credentials.get('ip_1267')),
            'sqabgp3-VR8': (lab_credentials.get('ip_1267')),
            'sqabgp3-VR9': (lab_credentials.get('ip_1264')),

            'sqabgp3-VR10': (lab_credentials.get('ip_1269')),
            'sqabgp3-VR11': (lab_credentials.get('ip_1268')),

            'sqabgp3-VR12': (lab_credentials.get('ip_1274')),
            'sqabgp3-VR13': (lab_credentials.get('ip_1273')),
            'sqabgp3-VR14': (lab_credentials.get('ip_1273'))
        }
        self.subnet_on_vr_nh = (lab_credentials.get('ip_1247'))
        self.bgp_on_vr = {}
        # tshark verification
        self.tv = {}
        # require vxoa 8152
        self.get_vxoa_8152 = 0
        # Overwrite init() to initialize variables
        # support_821x
        self.support_821x = True

        self.init()
        # SP session
        if len(self.sp_names) > 0:
            for name in self.sp_names:
                sp_conf = ApMgmGlobals.getApplianceByIndex(name)
                self.sps.append(sp_conf)
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            #sp_version = getApplianceVersion(self.spsessions[0], 'full')
            #self.step.genInfo("VXOA version: %s" % sp_version)
        # VR session
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        # TG session
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        # BGP cli
        self.BGPCli = BGPCli(self.sps, self.spsessions)

        # Downgrade to a specific <redacted-ip> version <redacted-ip>_65953
        # self.vxoa_8152 = '<redacted-ip>_65953'
        # self.image_8152 = 'http://hq-img-srv/builds/latest/image-<redacted-ip>_65953.img'
        # Change to use <redacted-ip>_73764 due to The image file <redacted-ip>_65953 is not found on hq-img-srv
        # self.vxoa_8152 = '<redacted-ip>_73764'
        # self.image_8152 = 'http://hq-img-srv/builds/latest/image-<redacted-ip>_73764.img'
        if self.get_vxoa_8152:
            # TODO: need to update the available VXOA branches accordingly
            self.vxoa_available = {
                # current branch: downgrade to which branch
                '8.1.7': (lab_credentials.get('ip_0351')),
                '8.1.9': '8.1.7',
                '8.2': '8.1.9',
                '8.3': '8.1.9',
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
            self.vxoa_8152 = [x for x in vxoa_list if x not in vxoa_boot_var['partition']][0]
            self.image_8152 = "http://hq-img-srv/builds/latest/image-%s.img" % self.vxoa_8152
            self.step.genInfo("Get 8.1 branch, vxoa_8152: %s, image_8152: %s" % (self.vxoa_8152, self.image_8152))
            # Skip to check errors in messages log file when case involved with appliance reboot
            self.skip_errors = True

        # Check if is VXOA 8.2.1.x+
        self.is_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))

    def before(self):
        pass

    def createTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions, wait_time=15)
        # Create new ones
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[sp])
            for tn in self.tunnels:
                if tn[-1] == sp:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    # sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for sp, sess in enumerate(self.spsessions):
            exp_name = self.sp_names[sp]
            exp_count = self.tunnels_count[sp]
            self.step.genStep("Verify tunnels are created and up/active on %s, Expected: %s" % (exp_name, exp_count))
            enough_tunnels = False
            for i in range(1, 11):
                sess.execute("no cli session paging enable")
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - ")
                count2 = response.count("passThrough_")
                count = count1 - count2
                if count > 0:
                    logging.info("%s tunnels are created and up/active except passThrough tunnels." % count)
                else:
                    logging.info("0 tunnels are created and up/active.")
                if count >= exp_count:
                    enough_tunnels = True
                    break
                time.sleep(15)
            assert_true(enough_tunnels, "Expected number of up tunnels are not setup.")

    def configBGPOnVR(self):
        for key in self.bgp_on_vr:
            vr_name = self.vr_names[int(key)]
            vr_sess = self.vrs[int(key)]['vr_sess']
            vr_bgp = self.bgp_on_vr[str(key)]
            vr_subnet = self.bgp_on_vr[str(key)]['subnet']
            vr_gw = self.subnet_on_vr_gw[str(vr_name)]
            self.step.genStep("Configure BGP on VR: %s" % vr_name)
            configVRBGPEnhanced(vr_sess, vr_bgp)
            self.step.genStep("Config a special Static routes %s on VR: %s" % (vr_subnet, vr_name))
            configVRRoutes(vr_sess, vr_subnet, vr_gw)

    def configBGPOnSP(self):
        for key in self.bgp_on_sp:
            sp = int(key)
            sp_bgp = self.bgp_on_sp[str(key)]
            self.step.genStep("Config BGP Peers on appliance: %s" % self.sp_names[sp])
            self.BGPCli.configBGP(sp, self.spsessions[sp], sp_bgp['config'], sp_bgp['neighbor'], self.bgp_phase)

    def configSubnetOnSP(self):
        for key in self.bgp_on_sp:
            sp = int(key)
            sn = self.bgp_on_sp[str(key)]['subnet']
            beyond_821x = compareApplianceVersion(self.spsessions[sp], (lab_credentials.get('ip_0368')))
            for subnet in sn:
                self.step.genStep("Config user subnet [%s] on appliance %s" % (subnet, self.sp_names[sp]))
                self.spsessions[sp].execute('no subnet %s' % subnet)
                if beyond_821x:
                    self.spsessions[sp].execute('subnet %s' % subnet)
                else:
                    self.spsessions[sp].execute('subnet %s advertize enable' % subnet)
                    self.spsessions[sp].execute('subnet %s advertize-bgp enable' % subnet)
                    self.spsessions[sp].execute('subnet %s advertize-ospf enable' % subnet)
                    self.spsessions[sp].execute('subnet %s metric 50' % subnet)
                    self.spsessions[sp].execute('subnet %s dir any' % subnet)

    def enableSubnetSharingAndBGPRedistribute(self, status='enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_names[sp]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_names[sp]))
            configLocalSubnetsSharing(sess, status)

            is_821x = compareApplianceVersion(sess, (lab_credentials.get('ip_0368')))
            if is_821x:
                set_flag = 'permit' if status == 'enable' else 'deny'
                self.step.genStep("Redistribute routes to SD-WAN Fabric %s BGP on %s" % (set_flag, self.sp_names[sp]))
                # By CLI with default_rtmap_to_subsh
                # sess.execute('rtmap default_rtmap_to_subsh 65535 set setstr action:%s' % set_flag)
                # By CLI with custom custom_rtmap_to_subsh
                int_cli = "/cn/routing/rtmap/config/map/custom_rtmap_to_subsh/map_type value string subshare-out"
                sess.execute('internal set modify - %s' % int_cli)
                sess.execute('rtmap custom_rtmap_to_subsh 10 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 10 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local')
                sess.execute('rtmap custom_rtmap_to_subsh 10 set setstr action:%s' % set_flag)
                sess.execute('rtmap custom_rtmap_to_subsh 20 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 20 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp')
                sess.execute('rtmap custom_rtmap_to_subsh 20 set setstr action:%s' % set_flag)
                sess.execute('rtmap custom_rtmap_to_subsh 30 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 30 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf')
                sess.execute('rtmap custom_rtmap_to_subsh 30 set setstr action:%s' % set_flag)
                sess.execute('system auto-subnet route-map custom_rtmap_to_subsh outbound')
            else:
                self.step.genStep("%s 'Redistribute learned BGP routes to SP peers' on %s" % (status, self.sp_names[sp]))
                sess.execute('system auto-subnet bgp-redistribute %s' % status)

    def exchangeWaitTime(self, wait_time=30):
        self.step.genStep("Sleep %s seconds for BGP session to be Established and exchange routes" % wait_time)
        time.sleep(wait_time)

    def verifyBGPStatus(self, sp=0, nbr='', exp_status='Established'):
        if nbr != '':
            self.step.genStep("Verify BGP Peer [%s] status should be expected: %s" % (nbr, exp_status))
            ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr, exp_status)
            assert_true(ret)
        else:
            for sp, name in enumerate(self.sp_names):
                self.step.genStep("Verify BGP state on appliance: %s" % name)
                for i, nbr in enumerate(self.bgp_on_sp[str(sp)]['neighbor']):
                    self.step.genStep("Verify BGP Peer [%s] state should be expected: %s" % (nbr[0], exp_status))
                    ret = self.BGPCli.verifyBGPPeerState(self.spsessions[sp], nbr[0], exp_status)
                    assert_true(ret)

    def updateApplianceByCLI(self, sp_session, image):
        self.step.genStep('Install image: %s' % image)
        cliCmd = 'image install {}'.format(image)
        cliRet = sp_session.execute(cliCmd)

        if "in progress" in cliRet:
            self.step.genStep('Download/Install is in progress')

        self.step.genStep("Wait 15 seconds to check if download is happening")
        time.sleep(15)
        for num in range(1, 100):
            self.step.genStep('Download status check attempt {0}/100'.format(num))
            output = sp_session.execute('show image status')
            percent_complete = int(re.findall(r'Percent complete:\s*([\d+]*)', output, re.M)[0])
            if percent_complete == 100:
                self.step.genStep('Download done')
                break
            else:
                self.step.genStep('Sleep 10 seconds and check again')
                time.sleep(10)

        self.step.genStep('Wait 60 seconds for installing new image')
        time.sleep(60)

    def switchPartitionAndRebootAppliance(self, sp, next_version, empty_db = 0):
        self.switchPartition(sp, next_version)
        self.rebootAppliance(sp, empty_db)
        self.reconfigAppliance(sp, empty_db)
        self.verifyBootPartition(sp, next_version)

    def switchPartition(self, sp, next_version):
        boot_var = self.BGPCli.getBootVar(self.spsessions[sp])
        if next_version:
            if boot_var['partition'][0] == next_version:
                next_boot = 1
            else:
                next_boot = 2
            self.step.genInfo("Switch appliance to boot from partition: %s, vxoa: %s" % (next_boot, next_version))
            self.spsessions[sp].execute('boot system %d' % next_boot)

    def rebootAppliance(self, sp, empty_db = 0):
        self.spsessions[sp].execute('wr m', timeout=60)
        time.sleep(15)
        if empty_db == 1:
            try:
                self.spsessions[sp].execute('reboot empty-db')
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
        else:
            for num in range(1, 21):
                self.step.genStep("Retry the %d/20 times to reboot appliance in every 30 seconds" % num)
                try:
                    ret = self.spsessions[sp].execute('reboot', timeout=60)
                    if 'Request failed' not in ret:
                        self.step.genWarning("System shutdown initiated -- logging off.")
                        self.spsessions[sp].execute('exit')
                        self.spsessions[sp].execute('exit')
                        self.spsessions[sp].execute('exit')
                        break
                    else:
                        time.sleep(30)
                except Exception as e:
                    self.step.genWarning("System shutdown initiated ... This will take a few minutes ... reboot")
                    break
        session.waitForAppliancesToReboot([self.spsessions[sp]], final_wait=90)
        self.step.genStep("Regain appliance session")
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def reconfigAppliance(self, sp, empty_db = 0):
        if empty_db == 1:
            self.step.genStep("Appliance become server mode after reboot empty db, need to config again")
            cmd_1 = []
            cmd_2 = []
            init_script = self.sps[sp]['init_script']
            lines = init_script.split('\r\n')
            for line in lines:
                if 'mac address' in line and 'interface' in line:
                    cmd_1.append(line)
                elif 'create interface' in line or 'license' in line or 'system mode' in line:
                    cmd_1.append(line)
                elif 'portlist' in line:
                    cmd_1.append(line)
                else:
                    cmd_2.append(line)
            if len(cmd_1) > 0:
                self.step.genStep("Config appliance MAC, interface and license")
                list(map(lambda x: self.spsessions[sp].execute(x, timeout=60), cmd_1))
                self.step.genStep("Reboot appliance after configured MAC")
                self.rebootAppliance(sp)
            if len(cmd_2) > 0:
                self.step.genStep("Config appliance other settings")
                list(map(lambda x: self.spsessions[sp].execute(x, timeout=60), cmd_2))
                self.step.genStep("Reboot appliance after configured Other settings")
                self.rebootAppliance(sp)

    def verifyBootPartition(self, sp, next_version):
        ret = getApplianceVersion(self.spsessions[sp], 'full')
        self.step.genStep("Current VXOA version: %s" % ret)
        self.step.genInfo("Verify appliance current boot: %s, expected: %s" % (ret, next_version))
        assert_equal(ret.strip(), next_version)

    def verifyBGPAdvertise(self):
        pass

    def modifyBGPConfig(self):
        pass

    def verifyBGPBehavior(self):
        pass

    def systemVxoaBGPPhaseTwoTemp(self):
        if not self.support_821x:
            self.step.genInfo("This case is not supported on VXOA 8.2.1.x")
        else:
            self.before()

            self.configSubnetOnSP()
            self.enableSubnetSharingAndBGPRedistribute()

            self.configBGPOnVR()
            self.configBGPOnSP()

            self.exchangeWaitTime(60 if self.is_821x else 30)

            self.verifyBGPStatus()
            self.verifyBGPAdvertise()

            self.modifyBGPConfig()
            self.verifyBGPBehavior()

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.after()

            self.step.genStep("Remove static routes from VRs")
            for key in self.bgp_on_vr:
                vr_name = self.vr_names[int(key)]
                vr_sess = self.vrs[int(key)]['vr_sess']
                vr_subnet = self.bgp_on_vr[str(key)]['subnet']
                vr_gw = self.subnet_on_vr_gw[str(vr_name)]
                configVRRoutes(vr_sess, vr_subnet, vr_gw, 'remove')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Remove user subnet from SPs")
            for key in self.bgp_on_sp:
                sp = int(key)
                sn = self.bgp_on_sp[str(key)]['subnet']
                for subnet in sn:
                    self.step.genStep("Remove user subnet [%s] from appliance %s" % (subnet, self.sp_names[sp]))
                    self.spsessions[sp].execute('no subnet %s' % subnet)

            if len(self.tunnels) > 0:
                self.step.genStep("Remove tunnels")
                deleteTunnel(self.spsessions, wait_time=10)

            if len(self.tg_names) > 0:
                self.step.genStep('Close TGs.')
                clearAllTgInfos(self.tgs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)