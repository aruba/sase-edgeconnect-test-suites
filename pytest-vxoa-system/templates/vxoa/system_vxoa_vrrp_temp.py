import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import session
import re
import time
import copy

class SystemVxoaVRRPTemp(object):
    """
    Steps of this template:
    1.Config VRRP
    2.Verify VRRP Configuration
    3.Verify VRRP Statte
    4.Modify VRRP Params
    5.Verify VRRP Behavior

    author: jhuang
    """

    # Overload the 'init' method to initialize variables
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        # self.step.genInfo('Testbed Params: %s' % self.tb_params)

        # Variables
        self.ecvb_wan0 = self.tb_params['ecvc-wan0-ip']
        self.ecvb_lan0 = self.tb_params['ecvc-lan0-ip']

        self.ecvc_wan0 = self.tb_params['ecvc-wan0-ip']
        self.ecvc_lan0 = self.tb_params['ecvc-lan0-ip']
        self.ecvc_wan1 = self.tb_params['ecvc-wan1-ip']
        self.ecvc_lan1 = self.tb_params['ecvc-lan1-ip']

        self.ecva_wan0 = self.tb_params['ecva-wan0-ip']
        self.ecva_lan0 = self.tb_params['ecva-lan0-ip']
        #self.ecva_wan2 = self.tb_params['ecva-wan2-ip']
        #self.ecva_lan2 = self.tb_params['ecva-lan2-ip']

        self.vrrp_lan = self.tb_params['VRRP_L']

        # SPs
        self.sp_names = ['autovls-ecvb', 'autovls-ecvc']
        self.sps = []

        # VRRP Config
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1427')),
                    "adv_timer": 1,
                    "priority": 130,
                    "preempt": True,
                    "auth": "abcd",
                    "desc": "ecvb_vrrp_by_default"
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1427')),
                    "adv_timer": 1,
                    "priority": 100,
                    "preempt": True,
                    "auth": "efgh",
                    "desc": "ecvc_vrrp_by_default"
                }
            }
        }

        # VRRP Modify
        self.vrrp_mfg = {
            # SP
            '0': {
                # Group ID
                '200': {
                    "group_id": 200,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1420')),
                    "adv_timer": 5,
                    "priority": 230,
                    "preempt": True,
                    "auth": "abcd1234",
                    "desc": "ecvb_vrrp_by_Modify"
                }
            },
            '1': {
                '200': {
                    "group_id": 200,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1420')),
                    "adv_timer": 5,
                    "priority": 128,
                    "preempt": True,
                    "auth": "efgh5678",
                    "desc": "ecvc_vrrp_by_Modify"
                }
            }
        }
        # 100 Lan Side VLAN
        self.lan_vlan_subnet = (lab_credentials.get('ip_2641') + '/24')
        self.lan_vlan_count = 100
        self.lan_vlan_entry = {
            "ip": (lab_credentials.get('ip_2642')),
            "mask": 24,
            "wanNexthop": ("0.0.0.0"),
            "dhcp": False,
            "lanSide": True,
            "wanSide": False,
            "label": "",
            "harden": 0,
            "behindNAT": "none",
            "maxBW": {},
            "zone": 0,
            "comment": "",
            "vlan": 1
        }

        # Rest Type: user vxoa or gms rest api;
        self.vrrp_rest_type = 'vxoa'

        # reset vrrp at teardown
        self.vrrp_reset = 1

        # Overwrite init() to initialize variables
        self.init()

        # SP session
        if len(self.sp_names) > 0:
            for name in self.sp_names:
                sp_conf = ApMgmGlobals.getApplianceByIndex(name)
                self.sps.append(sp_conf)
            self.spsessions = [ApplianceSession(x) for x in self.sps]

        # GMS REST
        self.gms_rest = GmsRest()
        # Appliances
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo(appliances)
        # nePk
        b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.sp_nepk = [b_ne, c_ne]
        # Default Deployment
        self.step.genStep("Get Default Deployment")
        self.deployment_init_b = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_nepk[0])
        self.deployment_init_c = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_nepk[1])

    def before(self):
        pass

    def configVRRP(self, exp_cfg={}):
        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Config VRRP on appliance %s By CLI" % name)
            self.deleteVRRP(sp)
            self.addVRRP(sp, exp_cfg)

    def deleteVRRP(self, sp=0):
        self.step.genStep('Delete all existing VRRP configuration on %s.' % self.sp_names[sp])
        self.spsessions[sp].execute('no cli session paging enable')
        output = self.spsessions[sp].execute('show vrrp brief')
        lines = output.split("\r\n")
        lines_count = len(lines)
        for j in range(lines_count):
            row = lines[j].strip().split()
            if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                self.spsessions[sp].execute('no interface %s vrrp %s' % (row[0], row[1]))
        self.spsessions[sp].execute('wr m')

    def addVRRP(self, sp=0, exp_cfg={}):
        self.step.genStep('Add VRRP by CLI on %s.' % self.sp_names[sp])
        for key in exp_cfg[str(sp)]:
            exp_vrrp = exp_cfg[str(sp)][str(key)]
            v_if_id = "interface %s vrrp %s" % (exp_vrrp['interface'], exp_vrrp['group_id'])
            self.spsessions[sp].execute('%s ip %s' % (v_if_id, exp_vrrp['vipaddr']))
            self.spsessions[sp].execute('%s timers advertise %s' % (v_if_id, exp_vrrp['adv_timer']))
            self.spsessions[sp].execute('%s priority %s' % (v_if_id, exp_vrrp['priority']))
            self.spsessions[sp].execute('%s %s preempt' % ('no' if not exp_vrrp['preempt'] else '', v_if_id))
            self.spsessions[sp].execute('%s authentication %s' % (v_if_id, exp_vrrp['auth']))
            self.spsessions[sp].execute('%s description %s' % (v_if_id, exp_vrrp['desc']))
            self.spsessions[sp].execute('%s admin %s' % (v_if_id, str(exp_vrrp['enable']).lower()))
            self.spsessions[sp].execute('wr m')
            time.sleep(5)

    def configVRRPByRest(self, exp_cfg={}):
        for sp, name in enumerate(self.sp_names):
            vrrp_data = []
            for key in exp_cfg[str(sp)]:
                exp_vrrp = exp_cfg[str(sp)][str(key)]
                vrrp_tmp = {
                    "pkt_trace": False,
                    "adv_timer": exp_vrrp['adv_timer'],
                    "preempt": exp_vrrp['preempt'],
                    "holddown": 10,
                    "auth": exp_vrrp['auth'],
                    "desc": exp_vrrp['desc'],
                    "enable": exp_vrrp['enable'],
                    "priority": exp_vrrp['priority'],
                    "vipaddr": exp_vrrp['vipaddr'],
                    "interface": exp_vrrp['interface'],
                    "groupId": exp_vrrp['group_id']
                }
                vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            if self.vrrp_rest_type == 'gms':
                add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], vrrp_data)
            else:
                add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)

    def getVRRPByRest(self, sp=0):
        if self.vrrp_rest_type == 'gms':
            get_vrrp = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp])
        else:
            get_vrrp = applianceGetBySp(RestURL.VRRP, self.sps[sp])
        self.step.genInfo(get_vrrp)
        return get_vrrp

    def verifyVRRPConfigByRest(self, exp_cfg={}):
        self.step.genStep("Expected VRRP configuration as below:")
        self.step.genInfo(exp_cfg)
        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Verify VRRP configuration on appliance %s by REST API" % name)
            vrrp_rest = self.getVRRPByRest(sp)
            for key in exp_cfg[str(sp)]:
                exp_vrrp = exp_cfg[str(sp)][str(key)]
                for num, act_vrrp in enumerate(vrrp_rest):
                    if int(act_vrrp['groupId']) == int(key):
                        # self.step.genInfo('num: %s' % num)
                        # self.step.genInfo('exp vrrp: %s' % exp_vrrp)
                        # self.step.genInfo('act vrrp: %s' % act_vrrp)
                        assert_equal(str(act_vrrp['interface']), str(exp_vrrp['interface']))
                        assert_equal(str(act_vrrp['enable']).lower(), str(exp_vrrp['enable']).lower())
                        assert_equal(str(act_vrrp['vipaddr']), str(exp_vrrp['vipaddr']))
                        assert_equal(str(act_vrrp['adv_timer']), str(exp_vrrp['adv_timer']))
                        assert_equal(str(act_vrrp['priority']), str(exp_vrrp['priority']))
                        assert_equal(str(act_vrrp['preempt']),  str(exp_vrrp['preempt']))
                        assert_equal(str(act_vrrp['auth']), str(exp_vrrp['auth']))
                        assert_equal(str(act_vrrp['desc']), str(exp_vrrp['desc']))

    def getVRRPConfig(self, sp=0, if_name='lan0', group_id=10):
        self.spsessions[sp].execute("no cli session paging enable", timeout=60)
        applianceCliToShell(self.spsessions[sp])
        v_cmd = "sc sh run | grep 'interface %s vrrp %s'" % (if_name, group_id)
        ret_vrrp_cli = self.spsessions[sp].execute(v_cmd, timeout=200)
        applianceShellToCli(self.spsessions[sp])
        logging.info("ret_vrrp_cli: %s" % ret_vrrp_cli)
        return ret_vrrp_cli

    def verifyVRRPConfig(self, exp_cfg={}):
        self.step.genStep("Expected VRRP configuration as below:")
        self.step.genInfo(exp_cfg)
        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Verify VRRP configuration on appliance %s by CLI" % name)
            self.spsessions[sp].execute("no cli session paging enable", timeout=60)
            ret_show_run = self.spsessions[sp].execute("show vrrp", timeout=200)
            for key in exp_cfg[str(sp)]:
                exp_vrrp = exp_cfg[str(sp)][str(key)]
                expected_lines = [
                    "VRRP Interface {} - Group {}".format(exp_vrrp['interface'], exp_vrrp['group_id']),
                    "Virtual IP address        : {}".format(exp_vrrp['vipaddr']),
                    "VRRP Version              : 2",
                    "Admin                     : {}".format(exp_vrrp['enable'].lower()),
                    "Preemption Enabled        : {}".format('yes' if exp_vrrp['preempt'] else 'no'),
                    "Priority (configured)     : {}".format(exp_vrrp['priority']),
                    "Advertisement interval    : {} secs".format(exp_vrrp['adv_timer']),
                    # "Authentication String     : {}".format(exp_vrrp['auth']),
                    "Description String        : {}".format(exp_vrrp['desc'])
                ]

                for line in expected_lines:
                    self.step.genInfo("Verifying line: %s" % line)
                    assert_true(line in ret_show_run, f"Missing VRRP config line: {line}")

    def verifyVRRPParams(self, exp_cfg={}):
        # verify by reset
        self.verifyVRRPConfigByRest(exp_cfg)
        # verify by cli
        self.verifyVRRPConfig(exp_cfg)

    def rebootAppliance(self, sp=0):
        self.step.genStep('Reboot appliance: %s' % self.sp_names[sp])
        self.spsessions[sp].execute('wr m', timeout=60)
        time.sleep(15)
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
        session.waitForAppliancesToReboot([self.spsessions[sp]], final_wait=240)
        self.step.genStep("Regain appliance [%s] session" % self.sp_names[sp])
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])
        ret_sp_ver = self.spsessions[sp].execute("show version concise")
        self.step.genInfo(ret_sp_ver)

    def verifyTestScenarios(self):
        pass

    def waitVRRPToTakeEffect(self, wait_time=30):
        self.step.genStep("Sleep %s seconds to wait VRRP to take into effect." % wait_time)
        time.sleep(wait_time)

    def verifyOtherScenarios(self):
        pass

    def modifyLanSideMask(self, exp_mask=16):
        self.step.genStep("Modify Lan side mask to be: %s " % exp_mask)
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_nepk[0])
        for num, mode_ifs in enumerate(b_deployment['modeIfs']):
            if mode_ifs['ifName'] == 'lan0':
                b_deployment['modeIfs'][num]['applianceIPs'][0]['mask'] = exp_mask
                break
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_nepk[1])
        for num, mode_ifs in enumerate(c_deployment['modeIfs']):
            if mode_ifs['ifName'] == 'lan0':
                c_deployment['modeIfs'][num]['applianceIPs'][0]['mask'] = exp_mask
                break
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_nepk[0], b_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_nepk[1], c_deployment)

    def configLanSideVLANByRest(self):
        self.step.genStep("Configure %s VLAN interfaces on LAN0" % self.lan_vlan_count)
        # ecvb
        b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.step.genInfo("b_deployment(default): %s" % b_deployment)
        for mode_ifs in b_deployment['modeIfs']:
            if mode_ifs['ifName'] == 'lan0':
                for i in range(0, self.lan_vlan_count):
                    vlan_id = i + 1
                    vlan_ip = str(self.lan_vlan_subnet).replace('.0/24', '.%s' % vlan_id)
                    vlan_tmp = {
                        "ip": "%s" % vlan_ip,
                        "mask": "24",
                        "vlan": "%s" % vlan_id,
                        "subif": "",
                        "wanNexthop": "",
                        "wanSide": False,
                        "lanSide": True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {},
                        "zone": 0,
                        "comment": ""
                    }
                    # self.step.genInfo("vlan_id: %s, vlan_tmp: %s" % (vlan_id, vlan_tmp))
                    mode_ifs['applianceIPs'].append(vlan_tmp)
                break
        self.step.genInfo("b_deployment(vlan): %s" % b_deployment)
        cfg_b_dp = appliancePostBySp(RestURL.DEPLOYMENT, b_deployment, self.sps[0])
        self.step.genInfo(cfg_b_dp)
        # ecvc
        c_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.step.genInfo("c_deployment(default): %s" % c_deployment)
        for mode_ifs in c_deployment['modeIfs']:
            if mode_ifs['ifName'] == 'lan0':
                for i in range(0, self.lan_vlan_count):
                    vlan_id = i + 1
                    # Max Vlan is 127
                    vlan_ip = str(self.lan_vlan_subnet).replace('.0/24', '.%s' % (vlan_id+127))
                    vlan_tmp = {
                        "ip": "%s" % vlan_ip,
                        "mask": "24",
                        "vlan": "%s" % vlan_id,
                        "subif": "",
                        "wanNexthop": "",
                        "wanSide": False,
                        "lanSide": True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {},
                        "zone": 0,
                        "comment": ""
                    }
                    # self.step.genInfo("vlan_id: %s, vlan_tmp: %s" % (vlan_id, vlan_tmp))
                    mode_ifs['applianceIPs'].append(vlan_tmp)
                break
        self.step.genInfo("c_deployment(vlan): %s" % c_deployment)
        cfg_c_dp = appliancePostBySp(RestURL.DEPLOYMENT, c_deployment, self.sps[1])
        self.step.genInfo(cfg_c_dp)

    def after(self):
        pass

    def restoreVRRP(self, sp=0):
        self.step.genStep('Restore VRRP configurstion for appliance: %s' % self.sp_names[sp])
        # Remove
        self.deleteVRRP(sp)
        # And then restore config
        sp_db_init = self.sps[sp]['init_script'].split('\r\n')
        cmds = [x for x in sp_db_init if 'vrrp' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))
        self.spsessions[sp].execute('wr m')
        time.sleep(30)

    def systemVxoaVRRPTemp(self):
        self.before()
        self.verifyTestScenarios()
        self.waitVRRPToTakeEffect()
        self.verifyOtherScenarios()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.after()

            if self.vrrp_reset == 0:
                self.step.genStep('VRRP reset are skipped')
            else:
                for sp, name in enumerate(self.sp_names):
                    self.restoreVRRP(sp)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)